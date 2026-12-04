"""
Master Blender Builder for WISH Pastry 3D Storefront & Interior.

Runnable two ways:
  1. Headless CLI:
     blender --background --python scripts/build_wish_store_blender.py -- [--render] [--cutaway]
  2. Interactive inside Blender Scripting tab:
     Open this script and click Run Script.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, Optional, Sequence

import bpy

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from blender_helpers import (
    apply_render_mode_overrides,
    build_blender_material,
    clear_blender_scene,
    configure_world_and_render,
    create_camera,
    create_light,
    create_mesh_object,
    ensure_collections,
)
from wish_scene_spec import build_full_scene, validate_scene

ROOT_DIR = Path(__file__).resolve().parent.parent
TEXTURES_DIR = ROOT_DIR / "textures"
EXPORTS_DIR = ROOT_DIR / "exports"
RENDERS_DIR = ROOT_DIR / "renders"


def _extract_script_argv(raw_argv: Optional[Sequence[str]] = None) -> Sequence[str]:
    argv = list(sys.argv if raw_argv is None else raw_argv)
    if "--" in argv:
        return argv[argv.index("--") + 1 :]
    # When invoked directly with arguments without Blender wrapper
    if raw_argv is not None:
        return argv
    return []


def build_blender_scene(
    *,
    cutaway: bool = False,
    engine: str = "CYCLES",
    samples: int = 96,
    mode: str = "beauty",
    save_blend: bool = True,
    render_cameras: bool = False,
) -> Dict[str, object]:
    """Assemble complete WISH Pastry store inside Blender and optionally save/render."""
    mode_norm = str(mode).lower()
    if mode_norm not in ("beauty", "clay", "wireframe"):
        raise ValueError(f"Unsupported render mode '{mode}' (expected beauty|clay|wireframe)")

    scene_spec = build_full_scene(cutaway=cutaway)
    val_report = validate_scene(scene_spec)

    clear_blender_scene()
    scene = bpy.context.scene
    col_map = ensure_collections(scene, scene_spec.collections)

    # Materials
    mat_map: Dict[str, object] = {}
    used_mats = sorted({item.material for item in scene_spec.items})
    for mat_key in used_mats:
        mat_map[mat_key] = build_blender_material(scene_spec.materials[mat_key], TEXTURES_DIR)

    # Geometry objects (shared datablocks when identical)
    mesh_cache: Dict[tuple, object] = {}
    created_objs = 0
    for item in scene_spec.items:
        target_col = col_map[item.collection]
        create_mesh_object(item, mat_map[item.material], target_col, mesh_cache=mesh_cache)
        created_objs += 1

    # Lights & Cameras in 07_Lighting_Cameras
    lc_col = col_map["07_Lighting_Cameras"]
    for light_spec in scene_spec.lights:
        create_light(light_spec, lc_col)

    cam_objects = []
    for cam_spec in scene_spec.cameras:
        cam_obj = create_camera(cam_spec, lc_col)
        cam_objects.append(cam_obj)

    configure_world_and_render(scene, engine=engine, samples=samples, mode=mode_norm)
    apply_render_mode_overrides(scene, mode=mode_norm)
    if cam_objects:
        scene.camera = cam_objects[0]

    # Pack all external textures into .blend so the file is portable across machines
    try:
        bpy.ops.file.pack_all()
    except Exception:
        pass

    base_name = "WISH_Pastry_Store_Cutaway" if cutaway else "WISH_Pastry_Store_3D"
    mode_tag = "" if mode_norm == "beauty" else f"_{mode_norm}"
    blend_path = EXPORTS_DIR / f"{base_name}{mode_tag}.blend"
    if save_blend:
        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    rendered_paths = []
    if render_cameras and cam_objects:
        RENDERS_DIR.mkdir(parents=True, exist_ok=True)
        for cam_obj in cam_objects:
            scene.camera = cam_obj
            out_png = RENDERS_DIR / f"{cam_obj.name}{mode_tag}.png"
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)
            rendered_paths.append(str(out_png))

    return {
        "validation": val_report,
        "mode": mode_norm,
        "objects": created_objs,
        "unique_meshes": len(mesh_cache),
        "materials": len(mat_map),
        "images": len(bpy.data.images),
        "lights": len(scene_spec.lights),
        "cameras": len(cam_objects),
        "blend_path": str(blend_path) if save_blend else None,
        "rendered_paths": rendered_paths,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build WISH Pastry 3D Storefront inside Blender.")
    parser.add_argument("--cutaway", action="store_true", help="Skip cutaway_hide=True roof/fascia items.")
    parser.add_argument("--engine", default="CYCLES", choices=["CYCLES", "EEVEE"], help="Render engine.")
    parser.add_argument("--samples", type=int, default=96, help="Cycles render sample count.")
    parser.add_argument("--mode", default="beauty", choices=["beauty", "clay", "wireframe"], help="LookDev render mode.")
    parser.add_argument("--no-save", action="store_true", help="Skip saving .blend file (for dry-run tests).")
    parser.add_argument("--render", action="store_true", help="Render all 6 cameras to renders/*.png.")
    args = parser.parse_args(_extract_script_argv(argv))

    summary = build_blender_scene(
        cutaway=args.cutaway,
        engine=args.engine,
        samples=args.samples,
        mode=args.mode,
        save_blend=not args.no_save,
        render_cameras=args.render,
    )
    print(
        f"[WISH BLENDER BUILD OK] mode={summary['mode']} objects={summary['objects']} "
        f"(unique_meshes={summary['unique_meshes']}) materials={summary['materials']} "
        f"images={summary['images']} lights={summary['lights']} cameras={summary['cameras']}"
    )
    if summary["blend_path"]:
        print(f"Saved: {summary['blend_path']}")
    if summary["rendered_paths"]:
        print(f"Rendered {len(summary['rendered_paths'])} PNG views to {RENDERS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
