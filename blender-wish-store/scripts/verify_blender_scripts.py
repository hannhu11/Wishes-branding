"""
Static Compiler, AST Safety Auditor, V2 Geometry Verifier, and Mock Blender 3.6/4.x Harness.

Verifies ALL Python scripts in blender-wish-store/scripts/ without requiring
a full Blender desktop installation on this machine:
  1. `py_compile` on every .py file
  2. AST inspection for unguarded deprecated Blender APIs or hardcoded legacy/versioned socket keys
  3. V2 geometry engine audit: `triangulate_2d` across ALL `BRAND_VECTORS` + multi-hole frames,
     plus outward-CCW / finite / UV checks on ALL 19 primitive kinds
  4. Full end-to-end execution of `build_wish_store_blender.build_blender_scene(...)`
     under BOTH a strict Blender 4.2 mock AND a strict Blender 3.6 mock!
"""

from __future__ import annotations

import ast
import math
import py_compile
import sys
import types
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent


def compile_all_scripts() -> List[str]:
    py_files = sorted(SCRIPTS_DIR.glob("*.py"))
    compiled = []
    for p in py_files:
        py_compile.compile(str(p), doraise=True)
        compiled.append(p.name)
    return compiled


def ast_audit_blender_scripts() -> List[str]:
    """Check Blender scripts for unguarded deprecated attributes or hardcoded versioned sockets."""
    issues: List[str] = []
    versioned_bsdf_keys = {
        "Specular",
        "Specular IOR Level",
        "Transmission",
        "Transmission Weight",
        "Emission",
        "Emission Color",
        "Clearcoat",
        "Clearcoat Roughness",
        "Coat Weight",
        "Coat Roughness",
        "Subsurface",
        "Subsurface Weight",
        "Subsurface Scale",
        "Sheen",
        "Sheen Weight",
        "Sheen Roughness",
        "Sheen Tint",
    }
    for fname in ("blender_helpers.py", "build_wish_store_blender.py"):
        src_path = SCRIPTS_DIR / fname
        source = src_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(src_path))

        for node in ast.walk(tree):
            if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
                key = node.slice.value
                if key in versioned_bsdf_keys:
                    issues.append(f"{fname}:{node.lineno}: hardcoded versioned BSDF socket key '{key}'")
            if isinstance(node, ast.Attribute) and node.attr == "use_auto_smooth":
                if 'hasattr(mesh_data, "use_auto_smooth")' not in source and 'hasattr(mesh, "use_auto_smooth")' not in source:
                    issues.append(f"{fname}:{node.lineno}: unguarded use_auto_smooth access")
    return issues


def verify_v2_geometry_engine() -> Dict[str, Any]:
    """Verify multi-hole BRAND_VECTORS triangulation and all 19 V2 mesh constructors."""
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))

    from brand_vectors import BRAND_VECTORS
    from mesh_builder import _cross2, _signed_area_2d, build_local_mesh, triangulate_2d
    from scene_types import MeshItem

    shape_count = 0
    for key, entry in BRAND_VECTORS.items():
        for si, shp in enumerate(entry["shapes"]):
            outer = shp["outer"]
            holes = shp["holes"]
            tris = triangulate_2d(outer, holes if holes else None)
            flat = list(outer) + [pt for h in holes for pt in h]
            tri_area = sum(0.5 * _cross2(flat[a], flat[b], flat[c]) for a, b, c in tris)
            min_ta = min(0.5 * _cross2(flat[a], flat[b], flat[c]) for a, b, c in tris)
            exp_area = abs(_signed_area_2d(outer)) - sum(abs(_signed_area_2d(h)) for h in holes)
            assert abs(tri_area - exp_area) < 1e-6, f"{key}[{si}] area mismatch {tri_area} vs {exp_area}"
            assert min_ta >= -1e-12, f"{key}[{si}] clockwise/degenerate triangle {min_ta}"
            shape_count += 1

    # Multi-hole architectural window test
    win_outer = [(-2.0, -1.0), (2.0, -1.0), (2.0, 1.0), (-2.0, 1.0)]
    win_holes = [
        [(-1.6, -0.7), (-1.6, 0.7), (-0.6, 0.7), (-0.6, -0.7)],
        [(-0.4, -0.7), (-0.4, 0.7), (0.4, 0.7), (0.4, -0.7)],
        [(0.6, -0.7), (0.6, 0.7), (1.6, 0.7), (1.6, -0.7)],
    ]
    w_tris = triangulate_2d(win_outer, win_holes)
    w_flat = win_outer + [pt for h in win_holes for pt in h]
    w_area = sum(0.5 * _cross2(w_flat[a], w_flat[b], w_flat[c]) for a, b, c in w_tris)
    assert abs(w_area - 4.08) < 1e-6, f"Multi-hole window area mismatch: {w_area}"

    # All 21 primitives check
    smoke_items = [
        MeshItem("v_box", "01_Exterior_Facade", "box", "white_matte", params={"size": (1.0, 1.0, 1.0)}),
        MeshItem("v_bevel", "01_Exterior_Facade", "bevel_box", "white_matte", params={"size": (0.5, 0.4, 0.3), "bevel": 0.01}),
        MeshItem("v_rbox", "01_Exterior_Facade", "rounded_box", "white_matte", params={"size": (0.5, 0.4, 0.3), "radius": 0.03, "segments": 4}),
        MeshItem("v_wedge", "01_Exterior_Facade", "wedge", "white_matte", params={"size": (0.5, 0.4, 0.3)}),
        MeshItem("v_cyl", "01_Exterior_Facade", "cylinder", "white_matte", params={"radius": 0.1, "radius_top": 0.08, "height": 0.3, "segments": 24}),
        MeshItem("v_sph", "04_Pastries_Cakes", "sphere", "white_frosting", params={"radius": 0.1, "segments": 24, "rings": 12}),
        MeshItem("v_dome", "04_Pastries_Cakes", "dome", "cake_melon_frosting", params={"radius": 0.09, "height": 0.07, "segments": 48, "rings": 20}),
        MeshItem("v_torus", "04_Pastries_Cakes", "torus", "pink_hot", params={"major_radius": 0.1, "minor_radius": 0.02}),
        MeshItem("v_poly", "01_Exterior_Facade", "prism_poly", "pink_hot", params={"outer": BRAND_VECTORS["W_STAR_MARK"]["shapes"][0]["outer"], "holes": BRAND_VECTORS["W_STAR_MARK"]["shapes"][0]["holes"], "depth": 0.03, "axis": "Y"}),
        MeshItem("v_tube", "04_Pastries_Cakes", "tube_curve", "white_frosting", params={"points": [(0, 0, 0), (0.05, 0, 0.03), (0.1, 0.02, 0.01)], "radius": 0.01}),
        MeshItem("v_lathe", "04_Pastries_Cakes", "lathe", "white_ceramic", params={"profile": [(0, 0), (0.07, 0), (0.07, 0.01), (0.02, 0.02), (0.02, 0.09), (0.11, 0.10), (0.11, 0.115), (0, 0.115)], "segments": 36, "flute_count": 16, "flute_amp": 0.05}),
        MeshItem("v_fdome", "04_Pastries_Cakes", "fluted_dome", "melon_teal", params={"radius": 0.03, "height": 0.04, "flutes": 12, "flute_amp": 0.14, "twist_deg": 75.0}),
        MeshItem("v_drip", "04_Pastries_Cakes", "drip_crown", "glaze_caramel", params={"radius": 0.08, "height": 0.04, "drips": 12, "drop_min": 0.015, "drop_max": 0.042, "thick": 0.004, "rim_h": 0.010, "wave_amp": 0.002}),
        MeshItem("v_tuft", "06_Cafe_Seating_Decor", "tufted_cushion", "pink_velvet", params={"size": (1.2, 0.14, 0.55), "cols": 6, "rows": 1, "depth": 0.014, "bevel": 0.018}),
        MeshItem("v_crois", "04_Pastries_Cakes", "croissant_horn", "pastry_gold", params={"length": 0.13, "radius": 0.032, "lobes": 7, "curve_deg": 75.0}),
        MeshItem("v_roll", "04_Pastries_Cakes", "spiral_roll", "pastry_gold", params={"radius": 0.05, "height": 0.042, "turns": 2.3, "ribbon_w": 0.011}),
        MeshItem("v_tart", "04_Pastries_Cakes", "ruffled_cup", "pastry_gold", params={"r_bot": 0.024, "r_top": 0.038, "height": 0.026, "flutes": 28, "flute_amp": 0.0028}),
        MeshItem("v_awn", "01_Exterior_Facade", "wave_sheet", "awning_stripes", params={"width": 3.4, "depth": 1.0, "thick": 0.014, "waves": 14, "wave_amp": 0.022, "slope_deg": 24.0}),
        MeshItem("v_curt", "06_Cafe_Seating_Decor", "wave_sheet", "pink_curtain", params={"width": 1.1, "depth": 2.6, "thick": 0.014, "waves": 12, "wave_amp": 0.035, "pinch_z": -0.1, "pinch_scale": 0.28}),
        MeshItem("v_cherry", "04_Pastries_Cakes", "cherry_fruit", "cherry_gloss", params={"radius": 0.014}),
        MeshItem("v_bow", "05_Packaging_Gifts", "bow_ribbon", "mint_ribbon", params={"width": 0.14, "height": 0.06, "depth": 0.04}),
        MeshItem("v_shrub", "06_Cafe_Seating_Decor", "botanical_shrub", "foliage", params={"height": 0.65, "spread": 0.35, "seed": 42, "leaves": 85}),
    ]
    for it in smoke_items:
        md = build_local_mesh(it, convert_to_gltf_yup=False)
        assert np.all(np.isfinite(md.positions)) and np.all(np.isfinite(md.normals)) and np.all(np.isfinite(md.uvs))
        assert md.indices.max() < len(md.positions)
        if it.kind != "botanical_shrub":
            tris = md.positions[md.indices.reshape(-1, 3)].astype(np.float64)
            vol = float(np.sum(np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2]))) / 6.0)
            assert vol > 0.0, f"{it.name} non-positive signed volume {vol}"
        if it.kind == "dome":
            front_mask = (np.abs(md.positions[:, 0]) < 0.005) & (md.positions[:, 1] < -0.05) & (md.positions[:, 2] > 0.005)
            assert abs(float(md.uvs[front_mask, 0].mean()) - 0.5) < 0.02, "Dome front -Y must map to u=0.5"
        if it.kind == "croissant_horn":
            zmin_c = float(md.positions[:, 2].min())
            assert abs(zmin_c) < 1e-4, f"Croissant must rest at z=0, got {zmin_c}"
        if it.name == "v_curt":
            y_span = float(md.positions[:, 1].max() - md.positions[:, 1].min())
            assert y_span > 0.09, f"Curtain pleats too shallow: y_span={y_span}"

    # Verify fit_front_single (and translucent fit_front) maps ONLY front (-Y) face and pins back/side faces to (0.002, 0.002)
    for uv_m in ("fit_front", "fit_front_single"):
        neon_item = MeshItem(
            f"v_neon_{uv_m}",
            "06_Cafe_Seating_Decor",
            "box",
            "sign_neon_slogan",
            params={"size": (1.70, 0.006, 0.52)},
            uv_mode=uv_m,
        )
        md_neon = build_local_mesh(neon_item, convert_to_gltf_yup=False)
        front_m = md_neon.normals[:, 1] < -0.5
        back_m = md_neon.normals[:, 1] > -0.5
        assert float(md_neon.uvs[front_m, 0].max()) > 0.99 and float(md_neon.uvs[front_m, 0].min()) < 0.01
        assert np.allclose(md_neon.uvs[back_m], 0.002, atol=1e-5), "Back/sides of translucent decal must map to (0.002, 0.002)"

    return {"brand_shapes": shape_count, "primitives": 21}


# ---------------------------------------------------------------------------
# Strict Realistic Blender (bpy + mathutils) Mock Harness
# ---------------------------------------------------------------------------

def _install_blender_mock(version_profile: str = "4.2") -> Dict[str, Any]:
    """Install strict `bpy` and `mathutils` mock modules into sys.modules."""
    is_v4 = version_profile.startswith("4")

    mathutils_mod = types.ModuleType("mathutils")

    class MockEuler(tuple):
        pass

    class MockQuat:
        def __init__(self, direction: "MockVector"):
            self._dir = direction

        def to_euler(self) -> MockEuler:
            dx, dy, dz = self._dir.x, self._dir.y, self._dir.z
            yaw = math.atan2(dy, dx)
            pitch = math.atan2(dz, math.hypot(dx, dy))
            return MockEuler((pitch, 0.0, yaw))

    class MockVector:
        def __init__(self, coords):
            self.x, self.y, self.z = float(coords[0]), float(coords[1]), float(coords[2])

        @property
        def length(self) -> float:
            return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)

        def to_track_quat(self, track: str, up: str) -> MockQuat:
            assert track in ("-Z", "Z", "Y", "-Y", "X", "-X")
            assert up in ("X", "Y", "Z")
            return MockQuat(self)

    mathutils_mod.Vector = MockVector
    mathutils_mod.Euler = MockEuler

    if is_v4:
        bsdf_socket_names = (
            "Base Color",
            "Metallic",
            "Roughness",
            "IOR",
            "Alpha",
            "Normal",
            "Specular IOR Level",
            "Transmission Weight",
            "Coat Weight",
            "Coat Roughness",
            "Subsurface Weight",
            "Subsurface Scale",
            "Sheen Weight",
            "Sheen Roughness",
            "Sheen Tint",
            "Emission Color",
            "Emission Strength",
        )
    else:
        bsdf_socket_names = (
            "Base Color",
            "Metallic",
            "Roughness",
            "IOR",
            "Alpha",
            "Normal",
            "Specular",
            "Transmission",
            "Clearcoat",
            "Clearcoat Roughness",
            "Subsurface",
            "Sheen",
            "Sheen Roughness",
            "Sheen Tint",
            "Emission",
            "Emission Strength",
        )

    class MockSocket:
        def __init__(self, name: str, sock_type: str = "VALUE"):
            self.name = name
            self.type = sock_type
            self.default_value = None

    class MockSocketCollection:
        """Models Blender's bpy_prop_collection (iterable of Sockets, string/int subscriptable)."""

        def __init__(self, sockets: List[MockSocket]):
            self._list = list(sockets)
            self._by_name = {}
            for s in self._list:
                self._by_name.setdefault(s.name, s)

        def __iter__(self):
            return iter(self._list)

        def __len__(self) -> int:
            return len(self._list)

        def __contains__(self, key: Any) -> bool:
            if isinstance(key, str):
                return key in self._by_name
            return key in self._list

        def __getitem__(self, key: Any) -> MockSocket:
            if isinstance(key, int):
                return self._list[key]
            if key not in self._by_name:
                raise KeyError(f"[{version_profile}] Invalid shader socket '{key}'")
            return self._by_name[key]

    def _sock_col(pairs) -> MockSocketCollection:
        return MockSocketCollection([MockSocket(n, t) for n, t in pairs])

    class MockNode:
        def __init__(self, node_type: str, name: str):
            self.type = node_type
            self.name = name
            self.location = (0, 0)
            self.image = None
            if node_type == "BSDF_PRINCIPLED":
                self.subsurface_method = "BURLEY"
                self.inputs = _sock_col([
                    (k, "RGBA" if ("Color" in k or (k == "Sheen Tint" and is_v4)) else "VALUE")
                    for k in bsdf_socket_names
                ])
                self.outputs = _sock_col([("BSDF", "SHADER")])
            elif node_type == "TEX_COORD":
                self.inputs = _sock_col([])
                self.outputs = _sock_col([("UV", "VECTOR"), ("Object", "VECTOR"), ("Generated", "VECTOR")])
            elif node_type == "TEX_IMAGE":
                self.inputs = _sock_col([("Vector", "VECTOR")])
                self.outputs = _sock_col([("Color", "RGBA"), ("Alpha", "VALUE")])
            elif node_type == "TEX_NOISE":
                self.inputs = _sock_col([("Vector", "VECTOR"), ("Scale", "VALUE"), ("Detail", "VALUE"), ("Roughness", "VALUE")])
                self.outputs = _sock_col([("Fac", "VALUE"), ("Color", "RGBA")])
            elif node_type == "MAP_RANGE":
                self.inputs = _sock_col([("Value", "VALUE"), ("From Min", "VALUE"), ("From Max", "VALUE"), ("To Min", "VALUE"), ("To Max", "VALUE")])
                self.outputs = _sock_col([("Result", "VALUE")])
            elif node_type == "MATH":
                self.operation = "ADD"
                self.use_clamp = False
                self.inputs = _sock_col([("Value", "VALUE"), ("Value_1", "VALUE")])
                self.outputs = _sock_col([("Value", "VALUE")])
            elif node_type == "BUMP":
                self.inputs = _sock_col([("Strength", "VALUE"), ("Distance", "VALUE"), ("Height", "VALUE"), ("Normal", "VECTOR")])
                self.outputs = _sock_col([("Normal", "VECTOR")])
            elif node_type == "AMBIENT_OCCLUSION":
                self.samples = 16
                self.inputs = _sock_col([("Color", "RGBA"), ("Distance", "VALUE")])
                self.outputs = _sock_col([("Color", "RGBA"), ("AO", "VALUE")])
            elif node_type == "WIREFRAME":
                self.use_pixel_size = False
                self.inputs = _sock_col([("Size", "VALUE")])
                self.outputs = _sock_col([("Fac", "VALUE")])
            elif node_type == "BSDF_DIFFUSE":
                self.inputs = _sock_col([("Color", "RGBA"), ("Roughness", "VALUE")])
                self.outputs = _sock_col([("BSDF", "SHADER")])
            elif node_type == "MIX_SHADER":
                self.inputs = _sock_col([("Fac", "VALUE"), ("Shader", "SHADER"), ("Shader_1", "SHADER")])
                self.outputs = _sock_col([("Shader", "SHADER")])
            elif node_type == "OUTPUT_MATERIAL":
                self.inputs = _sock_col([("Surface", "SHADER")])
                self.outputs = _sock_col([])
            elif node_type == "COMP_RLAYERS":
                self.inputs = _sock_col([])
                self.outputs = _sock_col([("Image", "RGBA"), ("AO", "VALUE")])
            elif node_type == "COMP_GLARE":
                self.glare_type = "STREAKS"
                self.quality = "MEDIUM"
                self.threshold = 1.0
                self.size = 6
                self.mix = 0.0
                self.inputs = _sock_col([("Image", "RGBA")])
                self.outputs = _sock_col([("Image", "RGBA")])
            elif node_type == "COMP_LENSDIST":
                self.use_fit = False
                self.inputs = _sock_col([("Image", "RGBA"), ("Distort", "VALUE"), ("Dispersion", "VALUE")])
                self.outputs = _sock_col([("Image", "RGBA")])
            elif node_type == "COMP_COLORBALANCE":
                self.correction_method = "LIFT_GAMMA_GAIN"
                self.lift = (1.0, 1.0, 1.0)
                self.gamma = (1.0, 1.0, 1.0)
                self.gain = (1.0, 1.0, 1.0)
                self.inputs = _sock_col([("Image", "RGBA")])
                self.outputs = _sock_col([("Image", "RGBA")])
            elif node_type == "COMP_COMPOSITE":
                self.inputs = _sock_col([("Image", "RGBA")])
                self.outputs = _sock_col([])
            elif node_type == "SEPARATE_COLOR":
                self.inputs = _sock_col([("Color", "RGBA")])
                self.outputs = _sock_col([("Red", "VALUE"), ("Green", "VALUE"), ("Blue", "VALUE")])
            elif node_type == "NORMAL_MAP":
                self.inputs = _sock_col([("Strength", "VALUE"), ("Color", "RGBA")])
                self.outputs = _sock_col([("Normal", "VECTOR")])
            elif node_type == "MIX":
                self.data_type = "FLOAT"
                self.blend_type = "MIX"
                self.clamp_result = True
                self.inputs = _sock_col([
                    ("Factor", "VALUE"),
                    ("A", "RGBA"),
                    ("B", "RGBA"),
                ])
                self.outputs = _sock_col([("Result", "RGBA")])
            elif node_type == "TEX_SKY":
                self.sky_type = "HOSEK_WILKIE"
                self.sun_disc = True
                self.sun_elevation = 0.5
                self.sun_rotation = 0.0
                self.air_density = 1.0
                self.dust_density = 1.0
                self.ozone_density = 1.0
                self.inputs = _sock_col([])
                self.outputs = _sock_col([("Color", "RGBA")])
            elif node_type == "BACKGROUND":
                self.inputs = _sock_col([("Color", "RGBA"), ("Strength", "VALUE")])
                self.outputs = _sock_col([("Background", "SHADER")])
            else:
                self.inputs = _sock_col([])
                self.outputs = _sock_col([])

    class MockNodeList(list):
        def new(self, bl_idname: str) -> MockNode:
            mapping = {
                "ShaderNodeBsdfPrincipled": ("BSDF_PRINCIPLED", "Principled BSDF"),
                "ShaderNodeTexCoord": ("TEX_COORD", "Texture Coordinate"),
                "ShaderNodeTexImage": ("TEX_IMAGE", "Image Texture"),
                "ShaderNodeTexNoise": ("TEX_NOISE", "Noise Texture"),
                "ShaderNodeMapRange": ("MAP_RANGE", "Map Range"),
                "ShaderNodeMath": ("MATH", "Math"),
                "ShaderNodeBump": ("BUMP", "Bump"),
                "ShaderNodeAmbientOcclusion": ("AMBIENT_OCCLUSION", "Ambient Occlusion"),
                "ShaderNodeWireframe": ("WIREFRAME", "Wireframe"),
                "ShaderNodeBsdfDiffuse": ("BSDF_DIFFUSE", "Diffuse BSDF"),
                "ShaderNodeMixShader": ("MIX_SHADER", "Mix Shader"),
                "ShaderNodeOutputMaterial": ("OUTPUT_MATERIAL", "Material Output"),
                "ShaderNodeSeparateColor": ("SEPARATE_COLOR", "Separate Color"),
                "ShaderNodeNormalMap": ("NORMAL_MAP", "Normal Map"),
                "ShaderNodeMix": ("MIX", "Mix"),
                "ShaderNodeTexSky": ("TEX_SKY", "Sky Texture"),
                "ShaderNodeBackground": ("BACKGROUND", "Background"),
                "CompositorNodeRLayers": ("COMP_RLAYERS", "Render Layers"),
                "CompositorNodeGlare": ("COMP_GLARE", "Glare"),
                "CompositorNodeLensdist": ("COMP_LENSDIST", "Lens Distortion"),
                "CompositorNodeColorBalance": ("COMP_COLORBALANCE", "Color Balance"),
                "CompositorNodeComposite": ("COMP_COMPOSITE", "Composite"),
            }
            ntype, nname = mapping.get(bl_idname, (bl_idname, bl_idname))
            node = MockNode(ntype, nname)
            self.append(node)
            return node

        def clear(self) -> None:
            super().clear()

    class MockLinkList(list):
        def new(self, out_sock: MockSocket, in_sock: MockSocket) -> None:
            self.append((out_sock.name, in_sock.name))

    class MockNodeTree:
        def __init__(self, default_type: str):
            self.nodes = MockNodeList()
            self.links = MockLinkList()
            if default_type == "MATERIAL":
                self.nodes.new("ShaderNodeBsdfPrincipled")
            elif default_type == "WORLD":
                self.nodes.new("ShaderNodeBackground")

    class MockMaterial:
        def __init__(self, name: str):
            self.name = name
            self.users = 1
            self.use_nodes = True
            self.node_tree = MockNodeTree("MATERIAL")
            self.use_backface_culling = False
            if not is_v4:
                self.blend_method = "OPAQUE"

    class MockUVData:
        def __init__(self):
            self.uv = (0.0, 0.0)

    class MockUVLayer:
        def __init__(self, name: str, loop_count: int):
            self.name = name
            self.data = [MockUVData() for _ in range(loop_count)]

    class MockPolygon:
        def __init__(self, loop_indices: range):
            self.loop_indices = loop_indices
            self.use_smooth = False

    class MockPolyList(list):
        def foreach_set(self, attr: str, values: List[Any]) -> None:
            assert len(values) == len(self)
            for p, v in zip(self, values):
                setattr(p, attr, v)

    class MockLoop:
        def __init__(self, vertex_index: int):
            self.vertex_index = vertex_index

    class MockMesh:
        def __init__(self, name: str):
            self.name = name
            self.users = 1
            self.materials: List[Any] = []
            self.vertices: List[Any] = []
            self.loops: List[MockLoop] = []
            self.polygons = MockPolyList()
            self.uv_layers = MockUVLayerCollection(self)
            if not is_v4:
                self.use_auto_smooth = False

        def from_pydata(self, verts, edges, faces) -> None:
            self.vertices = list(verts)
            loop_cursor = 0
            for f in faces:
                start = loop_cursor
                for vi in f:
                    self.loops.append(MockLoop(vi))
                    loop_cursor += 1
                self.polygons.append(MockPolygon(range(start, loop_cursor)))

        def normals_split_custom_set_from_vertices(self, norms) -> None:
            assert len(norms) == len(self.vertices)

        def update(self) -> None:
            pass

    class MockUVLayerCollection(list):
        def __init__(self, mesh: MockMesh):
            super().__init__()
            self._mesh = mesh

        def new(self, name: str = "UVMap") -> MockUVLayer:
            layer = MockUVLayer(name, len(self._mesh.loops))
            self.append(layer)
            return layer

    class MockImage:
        def __init__(self, filepath: str):
            self.name = Path(filepath).name
            self.filepath = filepath
            self.users = 1
            self.colorspace_settings = types.SimpleNamespace(name="sRGB")

    class MockLight:
        def __init__(self, name: str, kind: str):
            self.name = name
            self.type = kind
            self.users = 1
            self.color = (1.0, 1.0, 1.0)
            self.energy = 10.0
            self.size = 1.0
            self.shadow_soft_size = 0.25
            self.angle = 0.05

    class MockCamera:
        def __init__(self, name: str):
            self.name = name
            self.users = 1
            self._sensor_fit = "AUTO"
            self.lens_unit = "MILLIMETERS"
            self.angle = 0.8
            self.lens = 35.0
            self.clip_start = 0.1
            self.clip_end = 100.0

        @property
        def sensor_fit(self) -> str:
            return self._sensor_fit

        @sensor_fit.setter
        def sensor_fit(self, val: str) -> None:
            if val not in ("AUTO", "HORIZONTAL", "VERTICAL"):
                raise TypeError(f"[{version_profile}] Invalid camera sensor_fit '{val}'")
            self._sensor_fit = val

    class MockWorld:
        def __init__(self, name: str):
            self.name = name
            self.use_nodes = True
            self.node_tree = MockNodeTree("WORLD")

    class MockModifier:
        def __init__(self, name: str, mod_type: str):
            self.name = name
            self.type = mod_type

    class MockModifierList(list):
        def new(self, name: str, type: str) -> MockModifier:
            mod = MockModifier(name, type)
            self.append(mod)
            return mod

    class MockObject(dict):
        def __init__(self, name: str, data: Any):
            super().__init__()
            self.name = name
            self.data = data
            self.location = (0.0, 0.0, 0.0)
            self.rotation_mode = "XYZ"
            self.rotation_euler = (0.0, 0.0, 0.0)
            self.scale = (1.0, 1.0, 1.0)
            self.modifiers = MockModifierList()
            self.show_wire = False
            self.show_all_edges = False

    class MockObjLinks:
        def __init__(self, items: List[Any]):
            self._items = items

        def link(self, obj: Any) -> None:
            self._items.append(obj)

    class MockCollection:
        def __init__(self, name: str):
            self.name = name
            self.objects_list: List[Any] = []
            self.children_list: List["MockCollection"] = []
            self.objects = MockObjLinks(self.objects_list)
            self.children = MockObjLinks(self.children_list)

    class Store(list):
        def get(self, name: str) -> Any:
            for it in self:
                if it.name == name:
                    return it
            return None

        def remove(self, item: Any, do_unlink: bool = False) -> None:
            if item in self:
                super().remove(item)

    class MeshStore(Store):
        def new(self, name: str) -> MockMesh:
            m = MockMesh(name)
            self.append(m)
            return m

    class MatStore(Store):
        def new(self, name: str) -> MockMaterial:
            m = MockMaterial(name)
            self.append(m)
            return m

    class LightStore(Store):
        def new(self, name: str, type: str = "POINT") -> MockLight:
            l = MockLight(name, type)
            self.append(l)
            return l

    class CamStore(Store):
        def new(self, name: str) -> MockCamera:
            c = MockCamera(name)
            self.append(c)
            return c

    class WorldStore(Store):
        def new(self, name: str) -> MockWorld:
            w = MockWorld(name)
            self.append(w)
            return w

    class ColStore(Store):
        def new(self, name: str) -> MockCollection:
            c = MockCollection(name)
            self.append(c)
            return c

    class ObjStore(Store):
        def new(self, name: str, data: Any) -> MockObject:
            o = MockObject(name, data)
            self.append(o)
            return o

    class ImageStore(Store):
        def load(self, filepath: str, check_existing: bool = True) -> MockImage:
            if check_existing:
                for it in self:
                    if it.filepath == filepath:
                        return it
            img = MockImage(filepath)
            self.append(img)
            return img

    class MockViewSettings:
        def __init__(self):
            self._vt = "Filmic"
            self._look = "None"
            self.exposure = 0.0

        @property
        def view_transform(self) -> str:
            return self._vt

        @view_transform.setter
        def view_transform(self, val: str) -> None:
            allowed = ("AgX", "Filmic") if is_v4 else ("Filmic", "Standard")
            if val not in allowed:
                raise TypeError(f"[{version_profile}] Unsupported view_transform '{val}'")
            self._vt = val

        @property
        def look(self) -> str:
            return self._look

        @look.setter
        def look(self, val: str) -> None:
            allowed = ("AgX - Medium High Contrast", "None") if is_v4 else ("Medium High Contrast", "None")
            if val not in allowed:
                raise TypeError(f"[{version_profile}] Unsupported look '{val}'")
            self._look = val

    class MockRenderSettings:
        def __init__(self):
            self._engine = "BLENDER_EEVEE_NEXT" if is_v4 else "BLENDER_EEVEE"
            self.resolution_x = 1920
            self.resolution_y = 1080
            self.resolution_percentage = 100
            self.filepath = ""
            self.use_freestyle = False
            self.image_settings = types.SimpleNamespace(file_format="PNG")

        @property
        def engine(self) -> str:
            return self._engine

        @engine.setter
        def engine(self, val: str) -> None:
            allowed = ("CYCLES", "BLENDER_EEVEE_NEXT") if is_v4 else ("CYCLES", "BLENDER_EEVEE")
            if val not in allowed:
                raise TypeError(f"[{version_profile}] Invalid engine '{val}'")
            self._engine = val

    root_col = MockCollection("Scene Collection")
    scene = types.SimpleNamespace(
        collection=root_col,
        world=None,
        camera=None,
        use_nodes=False,
        node_tree=MockNodeTree("COMPOSITOR"),
        view_layers=[types.SimpleNamespace(use_pass_ambient_occlusion=False)],
        render=MockRenderSettings(),
        cycles=types.SimpleNamespace(
            samples=128,
            use_denoising=True,
            denoiser="OPENIMAGEDENOISE",
            denoising_input_passes="RGB_ALBEDO_NORMAL",
            use_adaptive_sampling=True,
            adaptive_threshold=0.01,
        ),
        view_settings=MockViewSettings(),
    )

    data = types.SimpleNamespace(
        objects=ObjStore(),
        collections=ColStore(),
        meshes=MeshStore(),
        materials=MatStore(),
        lights=LightStore(),
        cameras=CamStore(),
        images=ImageStore(),
        worlds=WorldStore(),
    )

    ops = types.SimpleNamespace(
        file=types.SimpleNamespace(pack_all=lambda: {"FINISHED"}),
        wm=types.SimpleNamespace(save_as_mainfile=lambda filepath="": {"FINISHED"}),
        render=types.SimpleNamespace(render=lambda write_still=False: {"FINISHED"}),
    )

    bpy_mod = types.ModuleType("bpy")
    bpy_mod.data = data
    bpy_mod.context = types.SimpleNamespace(scene=scene)
    bpy_mod.ops = ops

    sys.modules["bpy"] = bpy_mod
    sys.modules["mathutils"] = mathutils_mod
    return {"bpy": bpy_mod, "scene": scene}


def verify_mock_blender_run(version_profile: str) -> Dict[str, Any]:
    _install_blender_mock(version_profile)
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))

    for mod_name in ("blender_helpers", "build_wish_store_blender"):
        sys.modules.pop(mod_name, None)

    import build_wish_store_blender

    summary = build_wish_store_blender.build_blender_scene(
        cutaway=False,
        engine="CYCLES",
        samples=64,
        save_blend=False,
        render_cameras=False,
    )

    import bpy

    scene = bpy.context.scene
    assert len(bpy.data.collections) == 8, f"Expected 8 collections, got {len(bpy.data.collections)}"
    assert summary["cameras"] == 6, f"Expected 6 cameras, got {summary['cameras']}"
    assert all(cam.sensor_fit == "VERTICAL" for cam in bpy.data.cameras), (
        "All cameras must use sensor_fit='VERTICAL' to match glTF yfov"
    )
    assert scene.camera is not None, "Active scene camera not assigned"
    expected_vt = "AgX" if version_profile.startswith("4") else "Filmic"
    assert scene.view_settings.view_transform == expected_vt

    # Check Nishita sky node in world shader & Compositor Glare + OIDN + Modifiers + Clay/Wireframe modes
    sky_nodes = [n for n in scene.world.node_tree.nodes if getattr(n, "type", "") == "TEX_SKY"]
    assert sky_nodes and getattr(sky_nodes[0], "sky_type", "") == "NISHITA", "Expected Nishita sky texture"
    glare_nodes = [n for n in scene.node_tree.nodes if getattr(n, "type", "") == "COMP_GLARE"]
    assert glare_nodes and getattr(glare_nodes[0], "glare_type", "") == "FOG_GLOW", "Expected FOG_GLOW Glare node"
    assert scene.cycles.denoiser == "OPENIMAGEDENOISE"
    assert any(getattr(m, "type", "") == "BEVEL" for o in bpy.data.objects for m in o.modifiers)
    assert any(getattr(m, "type", "") == "SUBSURF" for o in bpy.data.objects for m in o.modifiers)

    # Also test EEVEE cutaway, clay mode, and wireframe mode under this Blender version
    build_wish_store_blender.build_blender_scene(
        cutaway=True,
        engine="EEVEE",
        samples=32,
        mode="clay",
        save_blend=False,
        render_cameras=False,
    )
    assert scene.view_layers[0].use_pass_ambient_occlusion is True

    build_wish_store_blender.build_blender_scene(
        cutaway=False,
        engine="CYCLES",
        samples=16,
        mode="wireframe",
        save_blend=False,
        render_cameras=False,
    )
    assert scene.render.use_freestyle is True
    return summary


def main() -> int:
    compiled = compile_all_scripts()
    print(f"[1/4] py_compile OK ({len(compiled)} files): {', '.join(compiled)}")

    issues = ast_audit_blender_scripts()
    if issues:
        for iss in issues:
            print(f"[FAIL] AST audit: {iss}")
        return 1
    print("[2/4] AST Blender API audit OK (0 deprecated or unguarded patterns)")

    geom_stats = verify_v2_geometry_engine()
    print(
        f"[3/4] V2 geometry engine OK ({geom_stats['brand_shapes']} BRAND_VECTORS shapes + "
        f"multi-hole frames + all {geom_stats['primitives']} primitives)"
    )

    s4 = verify_mock_blender_run("4.2")
    s3 = verify_mock_blender_run("3.6")
    print(
        f"[4/4] Mock Blender 4.2 & 3.6 dry-run OK | "
        f"objects={s4['objects']}, meshes={s4['unique_meshes']}, "
        f"materials={s4['materials']}, images={s4['images']}, "
        f"lights={s4['lights']}, cameras={s4['cameras']} | "
        f"view_transform 4.2=AgX, 3.6=Filmic, sky=NISHITA"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
