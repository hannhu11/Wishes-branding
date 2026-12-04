"""
Blender 3.6 & 4.x Native Helpers for WISH Pastry 3D Storefront.

Handles Principled BSDF socket differences across Blender 3.6 and 4.x,
loads sRGB PNG textures, creates Collection hierarchy, builds geometry
with exact `v_blender = 1.0 - v_gltf` UVs, aims Lights & Cameras, and
configures Cycles/EEVEE with AgX / Filmic fallback color management.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, Optional, Sequence, Tuple

import bpy
from mathutils import Vector

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from mesh_builder import build_local_mesh
from scene_types import CameraSpec, LightSpec, MaterialSpec, MeshItem, hex_to_linear_rgba


def clear_blender_scene() -> None:
    """Remove all default objects and orphan datablocks for a clean build."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    for datablock_store in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.lights,
        bpy.data.cameras,
        bpy.data.images,
    ):
        for item in list(datablock_store):
            if item.users == 0:
                datablock_store.remove(item)


def ensure_collections(scene: Any, collection_names: Sequence[str]) -> Dict[str, Any]:
    """Create and link top-level WISH Collections to `scene.collection`."""
    mapping: Dict[str, Any] = {}
    for name in collection_names:
        col = bpy.data.collections.get(name)
        if col is None:
            col = bpy.data.collections.new(name)
            scene.collection.children.link(col)
        mapping[name] = col
    return mapping


def _find_principled_bsdf(node_tree: Any) -> Any:
    for node in node_tree.nodes:
        if getattr(node, "type", "") == "BSDF_PRINCIPLED":
            return node
    return None


def _set_bsdf_input(bsdf: Any, candidate_names: Sequence[str], value: Any) -> bool:
    """Set the first matching Principled BSDF socket across Blender 3.6 and 4.x."""
    for name in candidate_names:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return True
    return False


def _get_bsdf_input(bsdf: Any, candidate_names: Sequence[str]) -> Any:
    for name in candidate_names:
        if name in bsdf.inputs:
            return bsdf.inputs[name]
    return None


def build_blender_material(spec: MaterialSpec, textures_dir: Path) -> Any:
    """Create a Cycles/EEVEE PBR material compatible with Blender 3.6 and 4.x."""
    existing = bpy.data.materials.get(spec.name)
    if existing is not None:
        return existing

    mat = bpy.data.materials.new(name=spec.name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links

    bsdf = _find_principled_bsdf(nt)
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")

    base_rgba = hex_to_linear_rgba(spec.hex_color, spec.alpha)
    _set_bsdf_input(bsdf, ("Base Color",), base_rgba)
    _set_bsdf_input(bsdf, ("Metallic",), float(spec.metallic))
    _set_bsdf_input(bsdf, ("Roughness",), float(spec.roughness))
    _set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.5)
    _set_bsdf_input(bsdf, ("Alpha",), float(spec.alpha))

    if spec.transmission > 0.0:
        _set_bsdf_input(bsdf, ("Transmission Weight", "Transmission"), float(spec.transmission))
        _set_bsdf_input(bsdf, ("IOR",), 1.48)

    if spec.subsurface > 0.0:
        _set_bsdf_input(bsdf, ("Subsurface Weight", "Subsurface"), float(spec.subsurface))
        _set_bsdf_input(bsdf, ("Subsurface Scale",), 0.015)

    # Clearcoat on ceramic glazes, polished terrazzo, lacquers, cherries, and glazed tarts
    cc_weight = float(spec.clearcoat)
    cc_rough = float(spec.clearcoat_roughness)
    if cc_weight > 0.0:
        _set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), cc_weight)
        _set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), cc_rough)

    has_any_tex = bool(spec.texture_file or spec.normal_file or spec.orm_file)
    uv_node = None
    if has_any_tex:
        uv_node = nodes.new("ShaderNodeTexCoord")
        uv_node.location = (-860, 120)

    tex_node = None
    if spec.texture_file:
        tex_path = textures_dir / spec.texture_file
        if tex_path.is_file():
            img = bpy.data.images.load(str(tex_path), check_existing=True)
            img.colorspace_settings.name = "sRGB"
            tex_node = nodes.new("ShaderNodeTexImage")
            tex_node.image = img
            tex_node.location = (-560, 280)
            links.new(uv_node.outputs["UV"], tex_node.inputs["Vector"])

            if spec.alpha < 0.99 or "neon" in spec.texture_file.lower():
                alpha_sock = _get_bsdf_input(bsdf, ("Alpha",))
                if alpha_sock is not None and "Alpha" in tex_node.outputs:
                    links.new(tex_node.outputs["Alpha"], alpha_sock)

    orm_sep = None
    if spec.orm_file:
        orm_path = textures_dir / spec.orm_file
        if orm_path.is_file():
            orm_img = bpy.data.images.load(str(orm_path), check_existing=True)
            orm_img.colorspace_settings.name = "Non-Color"
            tex_orm = nodes.new("ShaderNodeTexImage")
            tex_orm.image = orm_img
            tex_orm.location = (-560, 0)
            links.new(uv_node.outputs["UV"], tex_orm.inputs["Vector"])

            orm_sep = nodes.new("ShaderNodeSeparateColor")
            orm_sep.location = (-300, 0)
            links.new(tex_orm.outputs["Color"], orm_sep.inputs["Color"])

            rough_sock = _get_bsdf_input(bsdf, ("Roughness",))
            if rough_sock is not None and "Green" in orm_sep.outputs:
                links.new(orm_sep.outputs["Green"], rough_sock)
            metal_sock = _get_bsdf_input(bsdf, ("Metallic",))
            if metal_sock is not None and "Blue" in orm_sep.outputs:
                links.new(orm_sep.outputs["Blue"], metal_sock)

    base_socket = _get_bsdf_input(bsdf, ("Base Color",))
    if base_socket is not None:
        if orm_sep is not None and "Red" in orm_sep.outputs:
            mix_ao = nodes.new("ShaderNodeMix")
            mix_ao.data_type = "RGBA"
            mix_ao.blend_type = "MULTIPLY"
            if hasattr(mix_ao, "clamp_result"):
                mix_ao.clamp_result = True
            mix_ao.location = (-160, 240)
            if "Factor" in mix_ao.inputs:
                mix_ao.inputs["Factor"].default_value = 0.65
            rgba_in = [s for s in mix_ao.inputs if getattr(s, "type", "") == "RGBA"]
            rgba_out = [s for s in mix_ao.outputs if getattr(s, "type", "") == "RGBA"]
            if len(rgba_in) >= 2 and rgba_out:
                if tex_node is not None:
                    links.new(tex_node.outputs["Color"], rgba_in[0])
                else:
                    rgba_in[0].default_value = base_rgba
                links.new(orm_sep.outputs["Red"], rgba_in[1])
                links.new(rgba_out[0], base_socket)
            elif tex_node is not None:
                links.new(tex_node.outputs["Color"], base_socket)
        elif tex_node is not None:
            links.new(tex_node.outputs["Color"], base_socket)

    if spec.normal_file:
        norm_path = textures_dir / spec.normal_file
        if norm_path.is_file():
            norm_img = bpy.data.images.load(str(norm_path), check_existing=True)
            norm_img.colorspace_settings.name = "Non-Color"
            tex_norm = nodes.new("ShaderNodeTexImage")
            tex_norm.image = norm_img
            tex_norm.location = (-560, -280)
            links.new(uv_node.outputs["UV"], tex_norm.inputs["Vector"])

            norm_map = nodes.new("ShaderNodeNormalMap")
            norm_map.location = (-260, -280)
            if "Strength" in norm_map.inputs:
                norm_map.inputs["Strength"].default_value = float(spec.normal_scale)
            links.new(tex_norm.outputs["Color"], norm_map.inputs["Color"])
            norm_sock = _get_bsdf_input(bsdf, ("Normal",))
            if norm_sock is not None:
                links.new(norm_map.outputs["Normal"], norm_sock)

    if spec.emission_hex and spec.emission_strength > 0.0:
        em_rgba = hex_to_linear_rgba(spec.emission_hex, 1.0)
        em_socket = _get_bsdf_input(bsdf, ("Emission Color", "Emission"))
        if tex_node is not None and em_socket is not None:
            links.new(tex_node.outputs["Color"], em_socket)
        else:
            _set_bsdf_input(bsdf, ("Emission Color", "Emission"), em_rgba)
        _set_bsdf_input(bsdf, ("Emission Strength",), float(spec.emission_strength))

    is_rgba_decal = bool(spec.texture_file and (spec.alpha < 0.99 or "neon" in spec.texture_file.lower()))
    if (spec.alpha < 0.99 or is_rgba_decal) and hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True if is_rgba_decal else (not spec.double_sided)

    return mat


def _freeze_params(val: Any) -> Any:
    if isinstance(val, dict):
        return tuple((k, _freeze_params(val[k])) for k in sorted(val.keys()))
    if isinstance(val, (list, tuple)):
        return tuple(_freeze_params(v) for v in val)
    if isinstance(val, float):
        return round(val, 6)
    return val


def create_mesh_object(
    item: MeshItem,
    mat: Any,
    collection: Any,
    mesh_cache: Optional[Dict[Tuple[Any, ...], Any]] = None,
) -> Any:
    """Build a Blender Mesh object from `item`, converting UVs via `v_blender = 1.0 - v_gltf`."""
    cache_key = (
        item.kind,
        _freeze_params(item.params or {}),
        tuple(round(float(s), 6) for s in item.scale),
        item.uv_mode,
        tuple(round(float(u), 6) for u in item.uv_scale),
        bool(item.smooth),
        item.material,
    )

    if mesh_cache is not None and cache_key in mesh_cache:
        mesh_data = mesh_cache[cache_key]
    else:
        md = build_local_mesh(item, convert_to_gltf_yup=False)
        verts = [(float(p[0]), float(p[1]), float(p[2])) for p in md.positions]
        tris = md.indices.reshape(-1, 3)
        faces = [(int(a), int(b), int(c)) for a, b, c in tris]

        mesh_data = bpy.data.meshes.new(name=f"Mesh_{item.name}")
        mesh_data.from_pydata(verts, [], faces)
        mesh_data.materials.append(mat)

        # Assign per-loop UVs with Blender bottom-up V orientation (1.0 - v_gltf)
        uv_layer = mesh_data.uv_layers.new(name="UVMap")
        uv_coords = md.uvs
        for poly in mesh_data.polygons:
            for loop_idx in poly.loop_indices:
                v_idx = mesh_data.loops[loop_idx].vertex_index
                u = float(uv_coords[v_idx, 0])
                v_blender = 1.0 - float(uv_coords[v_idx, 1])
                uv_layer.data[loop_idx].uv = (u, v_blender)

        if mesh_data.polygons:
            mesh_data.polygons.foreach_set("use_smooth", [bool(item.smooth)] * len(mesh_data.polygons))

        # Guarded Blender 3.6 vs 4.1+ normal setup (use_auto_smooth removed in Blender 4.1)
        if hasattr(mesh_data, "use_auto_smooth"):
            mesh_data.use_auto_smooth = True
        if hasattr(mesh_data, "normals_split_custom_set_from_vertices"):
            v_norms = [(float(n[0]), float(n[1]), float(n[2])) for n in md.normals]
            mesh_data.normals_split_custom_set_from_vertices(v_norms)
        elif hasattr(mesh_data, "update"):
            mesh_data.update()

        if mesh_cache is not None:
            mesh_cache[cache_key] = mesh_data

    obj = bpy.data.objects.new(item.name, mesh_data)
    obj.location = (float(item.loc[0]), float(item.loc[1]), float(item.loc[2]))
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = tuple(math.radians(float(a)) for a in item.rot_deg)
    obj.scale = (1.0, 1.0, 1.0)
    if item.cutaway_hide:
        obj["wish_cutaway_hide"] = True

    collection.objects.link(obj)
    return obj


def _aim_euler_z_neg(loc: Sequence[float], target: Sequence[float]) -> Any:
    direction = Vector((target[0] - loc[0], target[1] - loc[1], target[2] - loc[2]))
    if direction.length < 1e-6:
        direction = Vector((0.0, 1.0, -0.3))
    return direction.to_track_quat("-Z", "Y").to_euler()


def create_light(spec: LightSpec, collection: Any) -> Any:
    """Create and aim a Blender Light (SUN, AREA, or POINT)."""
    light_data = bpy.data.lights.new(name=spec.name, type=spec.kind)
    light_data.color = hex_to_linear_rgba(spec.hex_color)[:3]
    light_data.energy = float(spec.energy)

    if spec.kind == "AREA" and hasattr(light_data, "size"):
        light_data.size = float(spec.size)
    elif spec.kind == "POINT" and hasattr(light_data, "shadow_soft_size"):
        light_data.shadow_soft_size = float(spec.size)
    elif spec.kind == "SUN" and hasattr(light_data, "angle"):
        light_data.angle = math.radians(max(0.5, min(float(spec.size), 20.0)))

    obj = bpy.data.objects.new(spec.name, light_data)
    obj.location = (float(spec.loc[0]), float(spec.loc[1]), float(spec.loc[2]))
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = _aim_euler_z_neg(spec.loc, spec.target)
    collection.objects.link(obj)
    return obj


def create_camera(spec: CameraSpec, collection: Any) -> Any:
    """Create and aim a Blender perspective Camera matching glTF vertical FOV."""
    cam_data = bpy.data.cameras.new(name=spec.name)
    cam_data.sensor_fit = "VERTICAL"
    cam_data.lens_unit = "FOV"
    cam_data.angle = math.radians(float(spec.fov_deg))
    cam_data.clip_start = 0.05
    cam_data.clip_end = 250.0

    obj = bpy.data.objects.new(spec.name, cam_data)
    obj.location = (float(spec.loc[0]), float(spec.loc[1]), float(spec.loc[2]))
    obj.rotation_mode = "XYZ"
    obj.rotation_euler = _aim_euler_z_neg(spec.loc, spec.target)
    collection.objects.link(obj)
    return obj


def configure_world_and_render(
    scene: Any,
    *,
    engine: str = "CYCLES",
    samples: int = 96,
    res_x: int = 1920,
    res_y: int = 1080,
) -> None:
    """Configure Nishita physical sky light, render engine, and AgX/Filmic color management."""
    # Physical Nishita Sky World Backdrop (warm morning daylight without harsh double sun disc)
    world = bpy.data.worlds.get("WISH_Sky_World") or bpy.data.worlds.new("WISH_Sky_World")
    scene.world = world
    world.use_nodes = True
    wnodes = world.node_tree.nodes
    wlinks = world.node_tree.links

    bg = None
    for n in wnodes:
        if getattr(n, "type", "") == "BACKGROUND":
            bg = n
            break
    if bg is None:
        bg = wnodes.new("ShaderNodeBackground")

    sky_tex = None
    for n in wnodes:
        if getattr(n, "type", "") == "TEX_SKY":
            sky_tex = n
            break
    if sky_tex is None:
        sky_tex = wnodes.new("ShaderNodeTexSky")
    sky_tex.location = (-300, 120)
    if hasattr(sky_tex, "sky_type"):
        sky_tex.sky_type = "NISHITA"
    if hasattr(sky_tex, "sun_disc"):
        sky_tex.sun_disc = False
    if hasattr(sky_tex, "sun_elevation"):
        sky_tex.sun_elevation = math.radians(38.0)
    if hasattr(sky_tex, "sun_rotation"):
        sky_tex.sun_rotation = math.radians(32.0)
    if hasattr(sky_tex, "air_density"):
        sky_tex.air_density = 1.0
    if hasattr(sky_tex, "dust_density"):
        sky_tex.dust_density = 0.75
    if hasattr(sky_tex, "ozone_density"):
        sky_tex.ozone_density = 1.2

    if "Color" in sky_tex.outputs and "Color" in bg.inputs:
        wlinks.new(sky_tex.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = hex_to_linear_rgba("#BDE0FE", 1.0)
    bg.inputs["Strength"].default_value = 0.28

    # Render Engine selection (supports Blender 3.6 & 4.x)
    req = engine.upper()
    if req == "CYCLES":
        scene.render.engine = "CYCLES"
        if hasattr(scene, "cycles"):
            scene.cycles.samples = int(samples)
            if hasattr(scene.cycles, "use_denoising"):
                scene.cycles.use_denoising = True
    else:
        for eevee_id in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                scene.render.engine = eevee_id
                break
            except Exception:
                continue

    scene.render.resolution_x = int(res_x)
    scene.render.resolution_y = int(res_y)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Color management: AgX (Blender 4.x) with Filmic fallback (Blender 3.6)
    vs = scene.view_settings
    for transform_name in ("AgX", "Filmic"):
        try:
            vs.view_transform = transform_name
            break
        except Exception:
            continue
    for look_name in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
        try:
            vs.look = look_name
            break
        except Exception:
            continue
    vs.exposure = 0.10
