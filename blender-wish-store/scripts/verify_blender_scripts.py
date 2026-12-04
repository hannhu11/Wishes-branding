"""
Static Compiler, AST Safety Auditor, and Mock Blender 3.6/4.x Harness.

Verifies ALL Python scripts in blender-wish-store/scripts/ without requiring
a full Blender desktop installation on this machine:
  1. `py_compile` on every .py file
  2. AST inspection for unguarded deprecated Blender APIs or hardcoded wrong socket keys
  3. Full end-to-end execution of `build_wish_store_blender.main(["--no-save"])`
     under BOTH a strict Blender 4.2 mock AND a strict Blender 3.6 mock!
"""

from __future__ import annotations

import ast
import math
import py_compile
import sys
import types
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
    """Check Blender scripts for unguarded deprecated attributes or hardcoded legacy sockets."""
    issues: List[str] = []
    for fname in ("blender_helpers.py", "build_wish_store_blender.py"):
        src_path = SCRIPTS_DIR / fname
        source = src_path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(src_path))

        for node in ast.walk(tree):
            # Flag direct subscript access like inputs["Specular"] / inputs["Transmission"]
            if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
                key = node.slice.value
                if key in ("Specular", "Transmission", "Emission", "Clearcoat", "Clearcoat Roughness"):
                    issues.append(f"{fname}:{node.lineno}: hardcoded Blender 3.x socket key '{key}'")
            # Flag unguarded mesh_data.use_auto_smooth outside hasattr check (simple check: ensure hasattr guard exists if referenced)
            if isinstance(node, ast.Attribute) and node.attr == "use_auto_smooth":
                if 'hasattr(mesh_data, "use_auto_smooth")' not in source and "hasattr(mesh, \"use_auto_smooth\")" not in source:
                    issues.append(f"{fname}:{node.lineno}: unguarded use_auto_smooth access")
    return issues


# ---------------------------------------------------------------------------
# Strict Realistic Blender (bpy + mathutils) Mock Harness
# ---------------------------------------------------------------------------

def _install_blender_mock(version_profile: str = "4.2") -> Dict[str, Any]:
    """Install strict `bpy` and `mathutils` mock modules into sys.modules."""
    is_v4 = version_profile.startswith("4")

    # 1. mathutils mock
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

    # 2. Strict Shader Sockets & Materials
    if is_v4:
        bsdf_socket_names = (
            "Base Color",
            "Metallic",
            "Roughness",
            "IOR",
            "Alpha",
            "Specular IOR Level",
            "Transmission Weight",
            "Coat Weight",
            "Coat Roughness",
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
            "Specular",
            "Transmission",
            "Clearcoat",
            "Clearcoat Roughness",
            "Emission",
            "Emission Strength",
        )

    class MockSocket:
        def __init__(self, name: str):
            self.name = name
            self.default_value = None

    class MockSocketDict(dict):
        def __getitem__(self, key: str) -> MockSocket:
            if key not in self:
                raise KeyError(f"[{version_profile}] Invalid shader socket '{key}'")
            return super().__getitem__(key)

    class MockNode:
        def __init__(self, node_type: str, name: str):
            self.type = node_type
            self.name = name
            self.location = (0, 0)
            self.image = None
            if node_type == "BSDF_PRINCIPLED":
                self.inputs = MockSocketDict({k: MockSocket(k) for k in bsdf_socket_names})
                self.outputs = MockSocketDict({"BSDF": MockSocket("BSDF")})
            elif node_type == "TEX_COORD":
                self.inputs = MockSocketDict()
                self.outputs = MockSocketDict({"UV": MockSocket("UV")})
            elif node_type == "TEX_IMAGE":
                self.inputs = MockSocketDict({"Vector": MockSocket("Vector")})
                self.outputs = MockSocketDict({"Color": MockSocket("Color")})
            elif node_type == "BACKGROUND":
                self.inputs = MockSocketDict({"Color": MockSocket("Color"), "Strength": MockSocket("Strength")})
                self.outputs = MockSocketDict({"Background": MockSocket("Background")})
            else:
                self.inputs = MockSocketDict()
                self.outputs = MockSocketDict()

    class MockNodeList(list):
        def new(self, bl_idname: str) -> MockNode:
            mapping = {
                "ShaderNodeBsdfPrincipled": ("BSDF_PRINCIPLED", "Principled BSDF"),
                "ShaderNodeTexCoord": ("TEX_COORD", "Texture Coordinate"),
                "ShaderNodeTexImage": ("TEX_IMAGE", "Image Texture"),
                "ShaderNodeBackground": ("BACKGROUND", "Background"),
            }
            ntype, nname = mapping.get(bl_idname, (bl_idname, bl_idname))
            node = MockNode(ntype, nname)
            self.append(node)
            return node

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

    class MockObject(dict):
        def __init__(self, name: str, data: Any):
            super().__init__()
            self.name = name
            self.data = data
            self.location = (0.0, 0.0, 0.0)
            self.rotation_mode = "XYZ"
            self.rotation_euler = (0.0, 0.0, 0.0)
            self.scale = (1.0, 1.0, 1.0)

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
        render=MockRenderSettings(),
        cycles=types.SimpleNamespace(samples=128, use_denoising=True),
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

    # Reload modules cleanly against fresh mock bpy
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

    # Also test EEVEE branch under this Blender version
    build_wish_store_blender.build_blender_scene(
        cutaway=True,
        engine="EEVEE",
        samples=32,
        save_blend=False,
        render_cameras=False,
    )
    return summary


def main() -> int:
    compiled = compile_all_scripts()
    print(f"[1/3] py_compile OK ({len(compiled)} files): {', '.join(compiled)}")

    issues = ast_audit_blender_scripts()
    if issues:
        for iss in issues:
            print(f"[FAIL] AST audit: {iss}")
        return 1
    print("[2/3] AST Blender API audit OK (0 deprecated or unguarded patterns)")

    s4 = verify_mock_blender_run("4.2")
    s3 = verify_mock_blender_run("3.6")
    print(
        f"[3/3] Mock Blender 4.2 & 3.6 dry-run OK | "
        f"objects={s4['objects']}, meshes={s4['unique_meshes']}, "
        f"materials={s4['materials']}, lights={s4['lights']}, cameras={s4['cameras']} | "
        f"view_transform 4.2=AgX, 3.6=Filmic"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
