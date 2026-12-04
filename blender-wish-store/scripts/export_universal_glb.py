"""
Universal GLB 2.0 + Wavefront OBJ/MTL Exporter for WISH Pastry 3D Storefront.

Generates:
  - exports/WISH_Pastry_Store_3D.glb       (Full Storefront + Interior + Roof)
  - exports/WISH_Pastry_Store_Cutaway.glb  (Dollhouse Cutaway skipping cutaway_hide=True)
  - exports/WISH_Pastry_Store_3D.obj       (Wavefront OBJ in Y-Up coordinates)
  - exports/WISH_Pastry_Store_3D.mtl       (Material library linking ../textures/*.png)
"""

from __future__ import annotations

import argparse
import io
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image as PILImage
import pygltflib as gltf_lib

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from mesh_builder import (
    BL_TO_GLTF_MAT,
    MeshData,
    _normalize_rows,
    _translucent_decal_materials,
    build_local_mesh,
    euler_xyz_to_matrix,
    rotation_matrix_to_quat_xyzw,
)
from scene_types import MaterialSpec, MeshItem, hex_to_linear_rgba, hex_to_rgba
from wish_scene_spec import SceneAssembly, build_full_scene, validate_scene

ROOT_DIR = Path(__file__).resolve().parent.parent
TEXTURES_DIR = ROOT_DIR / "textures"
EXPORTS_DIR = ROOT_DIR / "exports"


def _freeze_value(val: Any) -> Any:
    if isinstance(val, dict):
        return tuple((k, _freeze_value(val[k])) for k in sorted(val.keys()))
    if isinstance(val, (list, tuple)):
        return tuple(_freeze_value(v) for v in val)
    if isinstance(val, float):
        return round(val, 6)
    return val


def _geometry_cache_key(item: MeshItem, *, single_front: bool = False) -> Tuple[Any, ...]:
    return (
        item.kind,
        _freeze_value(item.params or {}),
        tuple(round(float(s), 6) for s in item.scale),
        item.uv_mode,
        tuple(round(float(u), 6) for u in item.uv_scale),
        bool(item.smooth),
        bool(single_front),
    )


def _pad_blob_4(blob: bytearray) -> int:
    """Pad byte buffer to a 4-byte boundary and return the aligned offset."""
    rem = len(blob) % 4
    if rem:
        blob.extend(b"\x00" * (4 - rem))
    return len(blob)


def _append_buffer_view(
    gltf: gltf_lib.GLTF2,
    blob: bytearray,
    raw_bytes: bytes,
    target: Optional[int],
    name: str = "",
) -> int:
    offset = _pad_blob_4(blob)
    blob.extend(raw_bytes)
    bv = gltf_lib.BufferView(
        buffer=0,
        byteOffset=offset,
        byteLength=len(raw_bytes),
        target=target,
        name=name or None,
    )
    gltf.bufferViews.append(bv)
    return len(gltf.bufferViews) - 1


def _append_accessor(
    gltf: gltf_lib.GLTF2,
    buffer_view_idx: int,
    component_type: int,
    count: int,
    acc_type: str,
    vmin: Optional[List[float]] = None,
    vmax: Optional[List[float]] = None,
) -> int:
    acc = gltf_lib.Accessor(
        bufferView=buffer_view_idx,
        byteOffset=0,
        componentType=component_type,
        count=count,
        type=acc_type,
        min=vmin,
        max=vmax,
    )
    gltf.accessors.append(acc)
    return len(gltf.accessors) - 1


def _encode_png_compact(tex_path: Path, *, keep_alpha: bool = True) -> Tuple[bytes, Dict[str, Any]]:
    """Load PNG, inspect channels, and re-save compactly."""
    with PILImage.open(tex_path) as img:
        has_alpha = False
        if keep_alpha and (img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)):
            rgba = img.convert("RGBA")
            alpha_min, _ = rgba.getchannel("A").getextrema()
            has_alpha = alpha_min < 255
            out_img = rgba if has_alpha else rgba.convert("RGB")
        else:
            out_img = img.convert("RGB")

        arr = np.asarray(out_img, dtype=np.float64) / 255.0
        meta = {
            "has_alpha": has_alpha,
            "mean_g": float(arr[:, :, 1].mean()) if arr.ndim == 3 and arr.shape[2] >= 2 else 1.0,
            "mean_b": float(arr[:, :, 2].mean()) if arr.ndim == 3 and arr.shape[2] >= 3 else 0.0,
            "max_b": float(arr[:, :, 2].max()) if arr.ndim == 3 and arr.shape[2] >= 3 else 0.0,
        }
        buf = io.BytesIO()
        out_img.save(buf, format="PNG", optimize=True)
        return buf.getvalue(), meta


def _camera_look_quaternion_gltf(loc_bl: Sequence[float], target_bl: Sequence[float]) -> Tuple[List[float], List[float]]:
    """Compute glTF Y-Up translation and rotation quaternion for a perspective camera.

    In glTF 2.0, camera looks along local -Z with local +Y up and local +X right.
    """
    pos = BL_TO_GLTF_MAT @ np.asarray(loc_bl, dtype=np.float64)
    tgt = BL_TO_GLTF_MAT @ np.asarray(target_bl, dtype=np.float64)
    forward = tgt - pos
    flen = float(np.linalg.norm(forward))
    forward = forward / (flen if flen > 1e-8 else 1.0)

    local_z = -forward
    world_up = np.array([0.0, 1.0, 0.0], dtype=np.float64)
    if abs(float(np.dot(local_z, world_up))) > 0.995:
        world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    local_x = np.cross(world_up, local_z)
    local_x = local_x / (float(np.linalg.norm(local_x)) or 1.0)
    local_y = np.cross(local_z, local_x)

    R_cam = np.column_stack([local_x, local_y, local_z])
    quat = rotation_matrix_to_quat_xyzw(R_cam)
    return [float(pos[0]), float(pos[1]), float(pos[2])], quat


def export_glb(scene: SceneAssembly, out_path: Path) -> Dict[str, Any]:
    """Compile a SceneAssembly into a binary glTF 2.0 (.glb) file."""
    out_path.parent.mkdir(parents=True, exist_ok=True)

    gltf = gltf_lib.GLTF2()
    gltf.asset = gltf_lib.Asset(version="2.0", generator="WISH Pastry Universal GLB Exporter 2.0")
    gltf.samplers = [
        gltf_lib.Sampler(
            magFilter=gltf_lib.LINEAR,
            minFilter=gltf_lib.LINEAR_MIPMAP_LINEAR,
            wrapS=gltf_lib.REPEAT,
            wrapT=gltf_lib.REPEAT,
        )
    ]

    blob = bytearray()
    extensions_used: set[str] = set()

    # 1. Embed only textures (BaseColor, Normal, ORM) actually referenced by items in this scene
    used_mat_keys = sorted({item.material for item in scene.items})
    texture_cache: Dict[str, int] = {}
    tex_meta: Dict[str, Dict[str, Any]] = {}

    def _pack_texture(filename: Optional[str], *, keep_alpha: bool) -> None:
        if not filename or filename in texture_cache:
            return
        tex_path = TEXTURES_DIR / filename
        if not tex_path.is_file():
            raise FileNotFoundError(f"Missing required texture PNG: {tex_path}")
        png_bytes, meta = _encode_png_compact(tex_path, keep_alpha=keep_alpha)
        bv_idx = _append_buffer_view(gltf, blob, png_bytes, target=None, name=f"img_{filename}")
        img_idx = len(gltf.images)
        gltf.images.append(
            gltf_lib.Image(bufferView=bv_idx, mimeType="image/png", name=filename)
        )
        tex_idx = len(gltf.textures)
        gltf.textures.append(
            gltf_lib.Texture(sampler=0, source=img_idx, name=filename)
        )
        texture_cache[filename] = tex_idx
        tex_meta[filename] = meta

    for mat_key in used_mat_keys:
        mat = scene.materials[mat_key]
        _pack_texture(mat.texture_file, keep_alpha=True)
        _pack_texture(mat.normal_file, keep_alpha=False)
        _pack_texture(mat.orm_file, keep_alpha=False)

    # 2. Build glTF PBR materials with Normal, ORM (AO + Roughness/Metallic), and KHR_materials_clearcoat
    mat_index_map: Dict[str, int] = {}
    for mat_key in used_mat_keys:
        spec = scene.materials[mat_key]
        base_rgba = list(hex_to_linear_rgba(spec.hex_color, spec.alpha))
        tex_info = (
            gltf_lib.TextureInfo(index=texture_cache[spec.texture_file])
            if spec.texture_file and spec.texture_file in texture_cache
            else None
        )

        normal_tex = (
            gltf_lib.NormalMaterialTexture(
                index=texture_cache[spec.normal_file],
                scale=float(spec.normal_scale),
            )
            if spec.normal_file and spec.normal_file in texture_cache
            else None
        )

        orm_tex_info = None
        occlusion_tex = None
        roughness_factor = float(spec.roughness)
        metallic_factor = float(spec.metallic)

        if spec.orm_file and spec.orm_file in texture_cache:
            orm_idx = texture_cache[spec.orm_file]
            orm_tex_info = gltf_lib.TextureInfo(index=orm_idx)
            occlusion_tex = gltf_lib.OcclusionTextureInfo(index=orm_idx, strength=0.85)
            om = tex_meta[spec.orm_file]
            roughness_factor = min(1.0, float(spec.roughness) / max(om["mean_g"], 0.15))
            if spec.metallic <= 0.0 and om["mean_b"] < 0.08 and om["max_b"] > 0.50:
                metallic_factor = 1.0

        pbr = gltf_lib.PbrMetallicRoughness(
            baseColorFactor=base_rgba,
            metallicFactor=metallic_factor,
            roughnessFactor=roughness_factor,
            baseColorTexture=tex_info,
            metallicRoughnessTexture=orm_tex_info,
        )

        emissive_factor = None
        emissive_tex = None
        mat_extensions: Dict[str, Any] = {}
        if spec.emission_hex and spec.emission_strength > 0.0:
            er, eg, eb, _ = hex_to_linear_rgba(spec.emission_hex)
            if spec.texture_file and spec.texture_file in texture_cache:
                emissive_tex = gltf_lib.TextureInfo(index=texture_cache[spec.texture_file])
            if spec.emission_strength > 1.0:
                emissive_factor = [float(er), float(eg), float(eb)]
                extensions_used.add("KHR_materials_emissive_strength")
                mat_extensions["KHR_materials_emissive_strength"] = {
                    "emissiveStrength": float(spec.emission_strength)
                }
            else:
                s = float(spec.emission_strength)
                emissive_factor = [float(er * s), float(eg * s), float(eb * s)]

        if spec.clearcoat > 0.0:
            extensions_used.add("KHR_materials_clearcoat")
            mat_extensions["KHR_materials_clearcoat"] = {
                "clearcoatFactor": float(spec.clearcoat),
                "clearcoatRoughnessFactor": float(spec.clearcoat_roughness),
            }

        if spec.sheen > 0.0:
            extensions_used.add("KHR_materials_sheen")
            mat_extensions["KHR_materials_sheen"] = {
                "sheenColorFactor": [
                    round(float(spec.sheen), 4),
                    round(float(spec.sheen) * 0.94, 4),
                    round(float(spec.sheen) * 0.97, 4),
                ],
                "sheenRoughnessFactor": float(spec.sheen_roughness),
            }

        if spec.transmission > 0.0:
            extensions_used.add("KHR_materials_transmission")
            extensions_used.add("KHR_materials_ior")
            mat_extensions["KHR_materials_transmission"] = {
                "transmissionFactor": round(float(spec.transmission), 4)
            }
            mat_extensions["KHR_materials_ior"] = {"ior": 1.52}

        has_tex_alpha = bool(spec.texture_file and tex_meta.get(spec.texture_file, {}).get("has_alpha", False))
        alpha_mode = "BLEND" if (spec.alpha < 0.99 or has_tex_alpha) else "OPAQUE"
        is_double_sided = False if has_tex_alpha else bool(spec.double_sided)
        mat_obj = gltf_lib.Material(
            name=spec.name,
            pbrMetallicRoughness=pbr,
            normalTexture=normal_tex,
            occlusionTexture=occlusion_tex,
            emissiveFactor=emissive_factor,
            emissiveTexture=emissive_tex,
            alphaMode=alpha_mode,
            doubleSided=is_double_sided,
            extensions=mat_extensions or None,
        )
        mat_index_map[mat_key] = len(gltf.materials)
        gltf.materials.append(mat_obj)

    # 3. Build shared geometry accessors and glTF meshes grouped by collection
    geom_accessor_cache: Dict[Tuple[Any, ...], Tuple[int, int, int, int]] = {}
    mesh_cache: Dict[Tuple[Tuple[Any, ...], int], int] = {}
    collection_children: Dict[str, List[int]] = {col: [] for col in scene.collections}

    for item in scene.items:
        item_spec = scene.materials[item.material]
        is_single_front = (
            item.uv_mode == "fit_front"
            and bool(item_spec.texture_file)
            and bool(tex_meta.get(item_spec.texture_file, {}).get("has_alpha", False) or item_spec.alpha < 0.99)
        )
        gkey = _geometry_cache_key(item, single_front=is_single_front)
        if gkey not in geom_accessor_cache:
            md: MeshData = build_local_mesh(item, convert_to_gltf_yup=True)
            pos = np.ascontiguousarray(md.positions, dtype=np.float32)
            norm = np.ascontiguousarray(md.normals, dtype=np.float32)
            uv = np.ascontiguousarray(md.uvs, dtype=np.float32)

            if len(pos) <= 65535:
                idx_arr = np.ascontiguousarray(md.indices, dtype=np.uint16)
                idx_comp = gltf_lib.UNSIGNED_SHORT
            else:
                idx_arr = np.ascontiguousarray(md.indices, dtype=np.uint32)
                idx_comp = gltf_lib.UNSIGNED_INT

            pos_min = [float(v) for v in pos.min(axis=0)]
            pos_max = [float(v) for v in pos.max(axis=0)]

            bv_pos = _append_buffer_view(gltf, blob, pos.tobytes(), gltf_lib.ARRAY_BUFFER)
            bv_norm = _append_buffer_view(gltf, blob, norm.tobytes(), gltf_lib.ARRAY_BUFFER)
            bv_uv = _append_buffer_view(gltf, blob, uv.tobytes(), gltf_lib.ARRAY_BUFFER)
            bv_idx = _append_buffer_view(gltf, blob, idx_arr.tobytes(), gltf_lib.ELEMENT_ARRAY_BUFFER)

            acc_pos = _append_accessor(gltf, bv_pos, gltf_lib.FLOAT, len(pos), gltf_lib.VEC3, pos_min, pos_max)
            acc_norm = _append_accessor(gltf, bv_norm, gltf_lib.FLOAT, len(norm), gltf_lib.VEC3)
            acc_uv = _append_accessor(gltf, bv_uv, gltf_lib.FLOAT, len(uv), gltf_lib.VEC2)
            acc_idx = _append_accessor(gltf, bv_idx, idx_comp, len(idx_arr), gltf_lib.SCALAR)

            geom_accessor_cache[gkey] = (acc_pos, acc_norm, acc_uv, acc_idx)

        acc_pos, acc_norm, acc_uv, acc_idx = geom_accessor_cache[gkey]
        mat_idx = mat_index_map[item.material]
        mkey = (gkey, mat_idx)
        if mkey not in mesh_cache:
            prim = gltf_lib.Primitive(
                attributes=gltf_lib.Attributes(
                    POSITION=acc_pos,
                    NORMAL=acc_norm,
                    TEXCOORD_0=acc_uv,
                ),
                indices=acc_idx,
                material=mat_idx,
                mode=4,
            )
            gltf_mesh = gltf_lib.Mesh(primitives=[prim], name=f"Mesh_{item.name}")
            mesh_idx = len(gltf.meshes)
            gltf.meshes.append(gltf_mesh)
            mesh_cache[mkey] = mesh_idx
        else:
            mesh_idx = mesh_cache[mkey]

        # Transform Blender loc & rot_deg into glTF Y-Up node transform
        loc_gltf = BL_TO_GLTF_MAT @ np.asarray(item.loc, dtype=np.float64)
        R_bl = euler_xyz_to_matrix(item.rot_deg)
        R_gltf = BL_TO_GLTF_MAT @ R_bl @ BL_TO_GLTF_MAT.T

        rotation_quat: Optional[List[float]] = None
        if not np.allclose(R_gltf, np.eye(3), atol=1e-7):
            rotation_quat = rotation_matrix_to_quat_xyzw(R_gltf)

        node = gltf_lib.Node(
            name=item.name,
            mesh=mesh_idx,
            translation=[float(loc_gltf[0]), float(loc_gltf[1]), float(loc_gltf[2])],
            rotation=rotation_quat,
        )
        node_idx = len(gltf.nodes)
        gltf.nodes.append(node)
        collection_children.setdefault(item.collection, []).append(node_idx)

    # 4. Add curated perspective cameras into 07_Lighting_Cameras
    for cam in scene.cameras:
        cam_idx = len(gltf.cameras)
        gltf.cameras.append(
            gltf_lib.Camera(
                name=cam.name,
                type="perspective",
                perspective=gltf_lib.Perspective(
                    yfov=math.radians(float(cam.fov_deg)),
                    znear=0.05,
                    zfar=200.0,
                ),
            )
        )
        cam_pos, cam_quat = _camera_look_quaternion_gltf(cam.loc, cam.target)
        cam_node_idx = len(gltf.nodes)
        gltf.nodes.append(
            gltf_lib.Node(
                name=cam.name,
                camera=cam_idx,
                translation=cam_pos,
                rotation=cam_quat,
            )
        )
        collection_children.setdefault("07_Lighting_Cameras", []).append(cam_node_idx)

    # 5. Collection hierarchy under root node
    root_children: List[int] = []
    for col_name in scene.collections:
        children = collection_children.get(col_name, [])
        if not children:
            continue
        col_node_idx = len(gltf.nodes)
        gltf.nodes.append(gltf_lib.Node(name=col_name, children=children))
        root_children.append(col_node_idx)

    root_idx = len(gltf.nodes)
    gltf.nodes.append(gltf_lib.Node(name="WISH_Pastry_Store", children=root_children))
    gltf.scenes = [gltf_lib.Scene(name="WISH_Pastry_Store_Scene", nodes=[root_idx])]
    gltf.scene = 0

    if extensions_used:
        gltf.extensionsUsed = sorted(extensions_used)

    _pad_blob_4(blob)
    gltf.buffers = [gltf_lib.Buffer(byteLength=len(blob))]
    gltf.set_binary_blob(bytes(blob))
    gltf.save_binary(str(out_path))

    return {
        "path": str(out_path),
        "bytes": out_path.stat().st_size,
        "nodes": len(scene.items),
        "unique_geoms": len(geom_accessor_cache),
        "meshes": len(gltf.meshes),
        "materials": len(gltf.materials),
        "textures": len(gltf.textures),
        "cameras": len(gltf.cameras),
    }


def export_obj_mtl(scene: SceneAssembly, obj_path: Path, *, max_obj_mb: float = 65.0) -> Dict[str, Any]:
    """Export Wavefront OBJ + MTL in Y-Up coordinates with relative ../textures/ paths."""
    obj_path.parent.mkdir(parents=True, exist_ok=True)
    mtl_path = obj_path.with_suffix(".mtl")

    translucent_mats = _translucent_decal_materials()

    # Estimate expanded OBJ text bytes at full detail; apply gentle curved-segment LOD if > max_obj_mb
    lod_factor = 1.0
    local_cache: Dict[Tuple[Any, ...], MeshData] = {}
    for candidate_lod in (1.0, 0.65, 0.45, 0.32, 0.25):
        est_v = 0
        est_t = 0
        probe_cache: Dict[Tuple[Any, ...], MeshData] = {}
        for item in scene.items:
            is_sf = item.uv_mode == "fit_front" and item.material in translucent_mats
            gk = _geometry_cache_key(item, single_front=is_sf)
            if gk not in probe_cache:
                probe_cache[gk] = build_local_mesh(item, convert_to_gltf_yup=False, lod_factor=candidate_lod)
            md_probe = probe_cache[gk]
            est_v += len(md_probe.positions)
            est_t += len(md_probe.indices) // 3
        est_mb = (est_v * 76 + est_t * 48) / (1024.0 * 1024.0)
        lod_factor = candidate_lod
        local_cache = probe_cache
        if est_mb <= max_obj_mb:
            break

    used_mat_keys = sorted({item.material for item in scene.items})

    # Write .mtl using sRGB reflectance values
    mtl_lines = [
        "# WISH Pastry 3D Storefront Material Library (V2 PBR)",
        f"# Materials: {len(used_mat_keys)}",
        "",
    ]
    for mat_key in used_mat_keys:
        spec: MaterialSpec = scene.materials[mat_key]
        r, g, b, _ = hex_to_rgba(spec.hex_color, spec.alpha)
        ns = max(4.0, (1.0 - spec.roughness) ** 2 * 512.0)
        ks = 0.25 + 0.65 * spec.metallic
        mtl_lines.append(f"newmtl {spec.name}")
        mtl_lines.append(f"Ka {r * 0.20:.4f} {g * 0.20:.4f} {b * 0.20:.4f}")
        mtl_lines.append(f"Kd {r:.4f} {g:.4f} {b:.4f}")
        mtl_lines.append(f"Ks {ks:.4f} {ks:.4f} {ks:.4f}")
        mtl_lines.append(f"Ns {ns:.2f}")
        mtl_lines.append(f"d {spec.alpha:.4f}")
        if spec.emission_hex and spec.emission_strength > 0.0:
            er, eg, eb, _ = hex_to_rgba(spec.emission_hex)
            es = min(spec.emission_strength, 2.5)
            mtl_lines.append(f"Ke {er * es:.4f} {eg * es:.4f} {eb * es:.4f}")
        mtl_lines.append("illum 2")
        if spec.texture_file:
            mtl_lines.append(f"map_Kd ../textures/{spec.texture_file}")
        if spec.normal_file:
            mtl_lines.append(f"map_Bump -bm {spec.normal_scale:.2f} ../textures/{spec.normal_file}")
        mtl_lines.append("")

    mtl_path.write_text("\n".join(mtl_lines), encoding="utf-8")

    # Write .obj in glTF Y-Up world coordinates (v_obj = 1.0 - v_gltf)
    obj_lines = [
        f"# WISH Pastry 3D Storefront & Interior (Y-Up Meters, lod_factor={lod_factor})",
        f"mtllib {mtl_path.name}",
        "",
    ]

    v_offset = 1
    vt_offset = 1
    vn_offset = 1
    total_tris = 0

    for item in scene.items:
        is_sf = item.uv_mode == "fit_front" and item.material in translucent_mats
        gk = _geometry_cache_key(item, single_front=is_sf)
        local_md = local_cache[gk]
        R_bl = euler_xyz_to_matrix(item.rot_deg)
        loc_bl = np.asarray(item.loc, dtype=np.float64)
        pos_bl = local_md.positions.astype(np.float64) @ R_bl.T + loc_bl
        norm_bl = _normalize_rows(local_md.normals.astype(np.float64) @ R_bl.T)
        pos_yup = (pos_bl @ BL_TO_GLTF_MAT.T).astype(np.float32)
        norm_yup = _normalize_rows(norm_bl @ BL_TO_GLTF_MAT.T).astype(np.float32)

        mat_name = scene.materials[item.material].name
        obj_lines.append(f"o {item.collection}")
        obj_lines.append(f"g {item.name}")
        obj_lines.append(f"usemtl {mat_name}")

        for px, py, pz in pos_yup:
            obj_lines.append(f"v {px:.5f} {py:.5f} {pz:.5f}")
        for u, v_gltf in local_md.uvs:
            obj_lines.append(f"vt {u:.4f} {1.0 - v_gltf:.4f}")
        for nx, ny, nz in norm_yup:
            obj_lines.append(f"vn {nx:.4f} {ny:.4f} {nz:.4f}")

        tris = local_md.indices.reshape(-1, 3)
        for i0, i1, i2 in tris:
            a_v, a_t, a_n = int(i0) + v_offset, int(i0) + vt_offset, int(i0) + vn_offset
            b_v, b_t, b_n = int(i1) + v_offset, int(i1) + vt_offset, int(i1) + vn_offset
            c_v, c_t, c_n = int(i2) + v_offset, int(i2) + vt_offset, int(i2) + vn_offset
            obj_lines.append(f"f {a_v}/{a_t}/{a_n} {b_v}/{b_t}/{b_n} {c_v}/{c_t}/{c_n}")

        n_verts = len(local_md.positions)
        v_offset += n_verts
        vt_offset += n_verts
        vn_offset += n_verts
        total_tris += len(tris)

    obj_path.write_text("\n".join(obj_lines), encoding="utf-8")

    return {
        "obj_path": str(obj_path),
        "mtl_path": str(mtl_path),
        "obj_bytes": obj_path.stat().st_size,
        "mtl_bytes": mtl_path.stat().st_size,
        "vertices": v_offset - 1,
        "triangles": total_tris,
        "lod_factor": lod_factor,
    }


def export_all() -> Dict[str, Any]:
    """Validate scene and generate Full GLB, Cutaway GLB, and OBJ/MTL outputs."""
    full_scene = build_full_scene(cutaway=False)
    report = validate_scene(full_scene)

    cutaway_scene = build_full_scene(cutaway=True)
    validate_scene(cutaway_scene)

    full_glb_info = export_glb(full_scene, EXPORTS_DIR / "WISH_Pastry_Store_3D.glb")
    cutaway_glb_info = export_glb(cutaway_scene, EXPORTS_DIR / "WISH_Pastry_Store_Cutaway.glb")
    obj_info = export_obj_mtl(full_scene, EXPORTS_DIR / "WISH_Pastry_Store_3D.obj")

    return {
        "validation": report,
        "full_glb": full_glb_info,
        "cutaway_glb": cutaway_glb_info,
        "obj": obj_info,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Export WISH Pastry 3D Storefront to GLB & OBJ/MTL.")
    parser.add_argument("--skip-obj", action="store_true", help="Export only Full and Cutaway GLBs.")
    args = parser.parse_args(argv)

    full_scene = build_full_scene(cutaway=False)
    report = validate_scene(full_scene)
    cutaway_scene = build_full_scene(cutaway=True)
    validate_scene(cutaway_scene)

    full_glb_info = export_glb(full_scene, EXPORTS_DIR / "WISH_Pastry_Store_3D.glb")
    cutaway_glb_info = export_glb(cutaway_scene, EXPORTS_DIR / "WISH_Pastry_Store_Cutaway.glb")

    print(
        f"[OK] WISH_Pastry_Store_3D.glb: {full_glb_info['bytes'] / (1024 * 1024):.2f} MB | "
        f"{full_glb_info['nodes']} items ({full_glb_info['unique_geoms']} unique geometries) | "
        f"{full_glb_info['textures']} PNG textures | {full_glb_info['cameras']} cameras"
    )
    print(
        f"[OK] WISH_Pastry_Store_Cutaway.glb: {cutaway_glb_info['bytes'] / (1024 * 1024):.2f} MB | "
        f"{cutaway_glb_info['nodes']} items ({report['cutaway_hidden_count']} roof/fascia hidden)"
    )

    if not args.skip_obj:
        obj_info = export_obj_mtl(full_scene, EXPORTS_DIR / "WISH_Pastry_Store_3D.obj")
        print(
            f"[OK] WISH_Pastry_Store_3D.obj: {obj_info['obj_bytes'] / (1024 * 1024):.2f} MB | "
            f"{obj_info['vertices']} verts | {obj_info['triangles']} tris"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
