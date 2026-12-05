"""
Thin Unifying Scene Assembler & Validator for WISH Pastry 3D Storefront.

Combines architectural shell (wish_arch_spec), pastry & packaging props (wish_props_spec),
materials (scene_types.build_default_materials), lights, and cameras into one validated
SceneAssembly consumed by both the Blender builder and the universal GLB/OBJ exporter.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

import scene_types
from scene_types import (
    COLLECTIONS,
    LAYOUT,
    CameraSpec,
    LightSpec,
    MaterialSpec,
    MeshItem,
    build_default_materials,
)
import wish_arch_spec
import wish_props_spec

VALID_KINDS = frozenset(
    {
        "box",
        "bevel_box",
        "rounded_box",
        "cylinder",
        "sphere",
        "dome",
        "torus",
        "wedge",
        "prism_poly",
        "tube_curve",
        "lathe",
        "fluted_dome",
        "drip_crown",
        "tufted_cushion",
        "croissant_horn",
        "spiral_roll",
        "ruffled_cup",
        "wave_sheet",
        "cherry_fruit",
        "bow_ribbon",
        "botanical_shrub",
    }
)

VALID_UV_MODES = frozenset(
    {
        "box",
        "fit_front",
        "fit_front_single",
        "fit_top",
        "planar_y",
        "planar_x",
        "planar_z",
        "tile",
    }
)


@dataclass
class SceneAssembly:
    """Complete assembled scene specification ready for export or Blender build."""

    items: List[MeshItem] = field(default_factory=list)
    materials: Dict[str, MaterialSpec] = field(default_factory=dict)
    lights: List[LightSpec] = field(default_factory=list)
    cameras: List[CameraSpec] = field(default_factory=list)
    collections: List[str] = field(default_factory=lambda: list(COLLECTIONS))
    layout: Dict[str, float] = field(default_factory=lambda: dict(LAYOUT))
    cutaway: bool = False


def build_full_scene(cutaway: bool = False) -> SceneAssembly:
    """Assemble architecture, props, materials, lights, and cameras.

    Args:
        cutaway: When True, skips items marked `cutaway_hide=True` to produce the
            Dollhouse Cutaway diorama view.
    """
    arch_items = list(wish_arch_spec.build_arch_items())
    prop_items = list(wish_props_spec.build_prop_items())
    all_items = arch_items + prop_items
    if cutaway:
        all_items = [item for item in all_items if not item.cutaway_hide]

    return SceneAssembly(
        items=all_items,
        materials=build_default_materials(),
        lights=list(wish_arch_spec.build_lights()),
        cameras=list(wish_arch_spec.build_cameras()),
        collections=list(COLLECTIONS),
        layout=dict(LAYOUT),
        cutaway=cutaway,
    )


def _is_finite_vec(vec: Sequence[float]) -> bool:
    return all(isinstance(v, (int, float)) and math.isfinite(float(v)) for v in vec)


def _validate_item_params(item: MeshItem) -> List[str]:
    """Validate primitive-specific parameter dicts for one MeshItem."""
    errors: List[str] = []
    p = item.params or {}
    k = item.kind

    if k in ("box", "bevel_box", "rounded_box", "wedge"):
        size = p.get("size")
        if not isinstance(size, (tuple, list)) or len(size) != 3 or not _is_finite_vec(size):
            errors.append(f"{item.name}: {k} requires 3-tuple 'size'")
        elif min(float(v) for v in size) <= 0.0:
            errors.append(f"{item.name}: {k} 'size' dimensions must be > 0, got {size}")
        if k == "rounded_box":
            rad = float(p.get("radius", 0.0))
            if not math.isfinite(rad) or rad < 0.0:
                errors.append(f"{item.name}: rounded_box invalid radius {rad}")
        elif k == "bevel_box":
            bev = float(p.get("bevel", 0.004))
            if not math.isfinite(bev) or bev < 0.0:
                errors.append(f"{item.name}: bevel_box invalid bevel {bev}")

    elif k == "cylinder":
        r = float(p.get("radius", 0.0))
        rt = float(p.get("radius_top", r))
        h = float(p.get("height", 0.0))
        if not (math.isfinite(r) and math.isfinite(rt) and math.isfinite(h)):
            errors.append(f"{item.name}: cylinder contains non-finite dimensions")
        elif h <= 0.0 or (r <= 0.0 and rt <= 0.0) or r < 0.0 or rt < 0.0:
            errors.append(f"{item.name}: cylinder invalid radii/height r={r}, rt={rt}, h={h}")

    elif k in ("sphere", "dome"):
        r = float(p.get("radius", 0.5))
        if not math.isfinite(r) or r <= 0.0:
            errors.append(f"{item.name}: {k} radius must be > 0, got {r}")

    elif k == "torus":
        maj = float(p.get("major_radius", p.get("major_r", p.get("radius", 0.0))))
        mn = float(p.get("minor_radius", p.get("minor_r", p.get("tube_radius", 0.0))))
        if not (math.isfinite(maj) and math.isfinite(mn)) or maj <= 0.0 or mn <= 0.0:
            errors.append(f"{item.name}: torus requires positive major/minor radii, got {maj}, {mn}")

    elif k == "prism_poly":
        depth = float(p.get("depth", p.get("height", p.get("thickness", 0.0))))
        axis = str(p.get("axis", "Z")).upper()
        if axis not in ("X", "Y", "Z"):
            errors.append(f"{item.name}: prism_poly invalid axis '{axis}'")
        shapes = p.get("shapes")
        if shapes is not None:
            if not isinstance(shapes, (list, tuple)) or len(shapes) == 0:
                errors.append(f"{item.name}: prism_poly 'shapes' must be non-empty")
            else:
                for si, sh in enumerate(shapes):
                    outer = sh.get("outer") if isinstance(sh, dict) else None
                    if not isinstance(outer, (list, tuple)) or len(outer) < 3:
                        errors.append(f"{item.name}: prism_poly shapes[{si}] invalid outer")
        else:
            pts = p.get("outer", p.get("points", p.get("points_2d")))
            if not isinstance(pts, (list, tuple)) or len(pts) < 3:
                errors.append(f"{item.name}: prism_poly requires >= 3 2D points ('points' or 'outer')")
            elif not all(len(pt) == 2 and _is_finite_vec(pt) for pt in pts):
                errors.append(f"{item.name}: prism_poly points contain invalid coordinates")
            holes = p.get("holes")
            if holes is not None:
                if not isinstance(holes, (list, tuple)):
                    errors.append(f"{item.name}: prism_poly 'holes' must be a sequence")
                else:
                    for hi, h in enumerate(holes):
                        if not isinstance(h, (list, tuple)) or len(h) < 3 or not all(len(pt) == 2 and _is_finite_vec(pt) for pt in h):
                            errors.append(f"{item.name}: prism_poly holes[{hi}] invalid")
        if not math.isfinite(depth) or depth <= 0.0:
            errors.append(f"{item.name}: prism_poly depth must be > 0, got {depth}")

    elif k == "tube_curve":
        pts = p.get("points")
        rad = float(p.get("radius", 0.0))
        if not isinstance(pts, (list, tuple)) or len(pts) < 2:
            errors.append(f"{item.name}: tube_curve requires >= 2 3D points")
        elif not all(len(pt) == 3 and _is_finite_vec(pt) for pt in pts):
            errors.append(f"{item.name}: tube_curve points contain invalid coordinates")
        if not math.isfinite(rad) or rad <= 0.0:
            errors.append(f"{item.name}: tube_curve radius must be > 0, got {rad}")

    elif k == "lathe":
        prof = p.get("profile")
        if not isinstance(prof, (list, tuple)) or len(prof) < 2:
            errors.append(f"{item.name}: lathe requires >= 2 (r, z) profile points")
        elif not all(len(pt) == 2 and _is_finite_vec(pt) and float(pt[0]) >= 0.0 for pt in prof):
            errors.append(f"{item.name}: lathe profile contains invalid or negative radius coordinates")

    elif k == "fluted_dome":
        if float(p.get("radius", 0.04)) <= 0.0 or float(p.get("height", 0.05)) <= 0.0:
            errors.append(f"{item.name}: fluted_dome radius and height must be > 0")

    elif k == "croissant_horn":
        if float(p.get("length", 0.13)) <= 0.0 or float(p.get("radius", 0.032)) <= 0.0:
            errors.append(f"{item.name}: croissant_horn length and radius must be > 0")

    elif k == "spiral_roll":
        if float(p.get("radius", 0.05)) <= 0.0 or float(p.get("height", 0.042)) <= 0.0 or float(p.get("turns", 2.3)) <= 0.0:
            errors.append(f"{item.name}: spiral_roll radius, height, and turns must be > 0")

    elif k == "ruffled_cup":
        rb = float(p.get("r_bot", 0.024))
        rt = float(p.get("r_top", 0.038))
        h = float(p.get("height", 0.026))
        if rb < 0.0 or rt <= 0.0 or h <= 0.0:
            errors.append(f"{item.name}: ruffled_cup invalid r_bot={rb}, r_top={rt}, height={h}")

    elif k == "wave_sheet":
        w = float(p.get("width", 1.0))
        d = float(p.get("height", p.get("depth", 1.0)))
        t = float(p.get("thick", 0.014))
        if w <= 0.0 or d <= 0.0 or t <= 0.0:
            errors.append(f"{item.name}: wave_sheet width, depth/height, thick must be > 0")

    elif k == "cherry_fruit":
        if float(p.get("radius", 0.014)) <= 0.0:
            errors.append(f"{item.name}: cherry_fruit radius must be > 0")

    elif k == "bow_ribbon":
        if float(p.get("width", 0.14)) <= 0.0 or float(p.get("height", 0.06)) <= 0.0 or float(p.get("depth", 0.04)) <= 0.0:
            errors.append(f"{item.name}: bow_ribbon width, height, depth must be > 0")

    elif k == "botanical_shrub":
        if float(p.get("height", 0.65)) <= 0.0 or float(p.get("spread", 0.35)) <= 0.0:
            errors.append(f"{item.name}: botanical_shrub height and spread must be > 0")

    elif k == "drip_crown":
        if float(p.get("radius", 0.09)) <= 0.0 or float(p.get("height", 0.045)) <= 0.0:
            errors.append(f"{item.name}: drip_crown radius and height must be > 0")
        if int(p.get("drips", 12)) < 3:
            errors.append(f"{item.name}: drip_crown drips must be >= 3")

    elif k == "tufted_cushion":
        size = p.get("size")
        if not isinstance(size, (tuple, list)) or len(size) != 3 or not _is_finite_vec(size):
            errors.append(f"{item.name}: tufted_cushion requires 3-tuple 'size'")
        elif min(float(v) for v in size) <= 0.0:
            errors.append(f"{item.name}: tufted_cushion 'size' dimensions must be > 0, got {size}")
        if int(p.get("cols", 6)) < 1 or int(p.get("rows", 1)) < 1:
            errors.append(f"{item.name}: tufted_cushion cols and rows must be >= 1")

    return errors


def validate_scene(scene: Optional[SceneAssembly] = None) -> Dict[str, object]:
    """Verify duplicate names, valid materials/collections/kinds, and scene bounds.

    Raises ValueError if any structural or spatial integrity violation is detected.
    Returns a summary dictionary when valid.
    """
    if scene is None:
        scene = build_full_scene(cutaway=False)

    errors: List[str] = []
    warnings: List[str] = []

    seen_mesh_names: set[str] = set()
    collection_counts: Dict[str, int] = {c: 0 for c in COLLECTIONS}
    cutaway_hidden_count = 0

    x_lo = LAYOUT["SITE_X_MIN"] - 16.0
    x_hi = LAYOUT["SITE_X_MAX"] + 16.0
    y_lo = LAYOUT["SITE_Y_MIN"] - 14.0
    y_hi = LAYOUT["SITE_Y_MAX"] + 4.0
    z_lo = -1.0
    z_hi = 12.0

    min_loc = [math.inf, math.inf, math.inf]
    max_loc = [-math.inf, -math.inf, -math.inf]

    for item in scene.items:
        if not item.name or not item.name.strip():
            errors.append("Encountered MeshItem with empty name")
        elif item.name in seen_mesh_names:
            errors.append(f"Duplicate MeshItem name: {item.name}")
        seen_mesh_names.add(item.name)

        if item.collection not in scene.collections:
            errors.append(f"{item.name}: unknown collection '{item.collection}'")
        else:
            collection_counts[item.collection] = collection_counts.get(item.collection, 0) + 1

        if item.material not in scene.materials:
            errors.append(f"{item.name}: unknown material '{item.material}'")

        if item.kind not in VALID_KINDS:
            errors.append(f"{item.name}: unsupported kind '{item.kind}'")

        if item.uv_mode not in VALID_UV_MODES:
            errors.append(f"{item.name}: unsupported uv_mode '{item.uv_mode}'")

        if not (_is_finite_vec(item.loc) and _is_finite_vec(item.rot_deg) and _is_finite_vec(item.scale)):
            errors.append(f"{item.name}: non-finite transform values")
        else:
            if any(abs(s) <= 1e-7 for s in item.scale):
                errors.append(f"{item.name}: degenerate zero scale {item.scale}")
            lx, ly, lz = item.loc
            min_loc = [min(min_loc[0], lx), min(min_loc[1], ly), min(min_loc[2], lz)]
            max_loc = [max(max_loc[0], lx), max(max_loc[1], ly), max(max_loc[2], lz)]
            if not (x_lo <= lx <= x_hi and y_lo <= ly <= y_hi and z_lo <= lz <= z_hi):
                errors.append(
                    f"{item.name}: loc {item.loc} outside site envelope "
                    f"X[{x_lo},{x_hi}] Y[{y_lo},{y_hi}] Z[{z_lo},{z_hi}]"
                )

        if item.cutaway_hide:
            cutaway_hidden_count += 1

        errors.extend(_validate_item_params(item))

    # Validate lights
    seen_lights: set[str] = set()
    for light in scene.lights:
        if light.name in seen_lights:
            errors.append(f"Duplicate LightSpec name: {light.name}")
        seen_lights.add(light.name)
        if light.kind not in ("SUN", "AREA", "POINT"):
            errors.append(f"Light {light.name}: invalid kind '{light.kind}'")
        if not (_is_finite_vec(light.loc) and _is_finite_vec(light.target)):
            errors.append(f"Light {light.name}: non-finite coordinates")

    # Validate cameras
    seen_cams: set[str] = set()
    for cam in scene.cameras:
        if cam.name in seen_cams:
            errors.append(f"Duplicate CameraSpec name: {cam.name}")
        seen_cams.add(cam.name)
        if not (_is_finite_vec(cam.loc) and _is_finite_vec(cam.target)):
            errors.append(f"Camera {cam.name}: non-finite coordinates")
        dist = math.dist(cam.loc, cam.target)
        if dist < 0.05:
            errors.append(f"Camera {cam.name}: loc and target coincide ({dist:.4f}m)")

    # Warn if any texture file listed in used materials is missing
    textures_dir = Path(__file__).resolve().parent.parent / "textures"
    used_materials = {item.material for item in scene.items}
    missing_textures: List[str] = []
    for mat_key in sorted(used_materials):
        mat = scene.materials.get(mat_key)
        if mat:
            for tf in (mat.texture_file, mat.normal_file, mat.orm_file):
                if tf and tf not in missing_textures:
                    if not (textures_dir / tf).is_file():
                        missing_textures.append(tf)
    if missing_textures:
        warnings.append(f"Missing texture PNGs in {textures_dir}: {missing_textures}")

    if errors:
        joined = "\n  - ".join(errors[:25])
        raise ValueError(f"Scene validation failed with {len(errors)} error(s):\n  - {joined}")

    return {
        "ok": True,
        "item_count": len(scene.items),
        "cutaway_hidden_count": cutaway_hidden_count,
        "light_count": len(scene.lights),
        "camera_count": len(scene.cameras),
        "used_material_count": len(used_materials),
        "collection_counts": collection_counts,
        "loc_bounds_min": tuple(round(v, 3) for v in min_loc),
        "loc_bounds_max": tuple(round(v, 3) for v in max_loc),
        "warnings": warnings,
    }


if __name__ == "__main__":
    full_scene = build_full_scene(cutaway=False)
    report = validate_scene(full_scene)
    cutaway_scene = build_full_scene(cutaway=True)
    print(f"WISH Scene Validated: {report['item_count']} full items / {len(cutaway_scene.items)} cutaway items")
    print(f"Lights: {report['light_count']} | Cameras: {report['camera_count']} | Materials used: {report['used_material_count']}")
    print(f"Collections: {report['collection_counts']}")
    if report["warnings"]:
        print(f"Warnings: {report['warnings']}")
