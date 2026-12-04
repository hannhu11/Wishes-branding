"""Audit wish_props_spec: true mesh world AABBs (mesh_builder V2 engine) -> contact-surface (no sink / no past-wall) report.

Usage: python audit_wish_props.py     (exit 1 when any violation is found)
"""
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import mesh_builder as MB  # noqa: E402
import wish_props_spec as W  # noqa: E402
from scene_types import LAYOUT  # noqa: E402


def world_aabb(it):
    P = MB.build_world_mesh(it, convert_to_gltf_yup=False).positions
    return P.min(axis=0), P.max(axis=0)


ZONES = (("win_", "win"), ("vit_", "vit"), ("mid_", "mid"), ("pos_", "ctr"), ("loy_", "ctr"), ("jar_", "ctr"),
         ("cnt_", "ctr"), ("tbl", "tbl"), ("pillow", "seat"), ("bar_", "bar"), ("ret_", "bar"), ("plant", "soil"))


def zone(name):
    n = name[len(W.PFX):] if name.startswith(W.PFX) else name
    for pre, key in ZONES:
        if n.startswith(pre):
            return key
    m = re.match(r"shf(\d)_(\d)", n)
    if m:
        return "shelf%s" % m.group(2)
    return None


def main():
    items = W.build_prop_items()
    surf = {"win": LAYOUT["Z_WINDOW_PLINTH"], "vit": LAYOUT["Z_VITRINE_BOTTOM"], "mid": LAYOUT["Z_VITRINE_MID"],
            "ctr": LAYOUT["Z_COUNTER_TOP"], "tbl": LAYOUT["Z_TABLE_TOP"], "seat": LAYOUT["Z_BANQUETTE_SEAT"],
            "bar": W.Z_REAR_BAR, "soil": W.Z_PLANTER_SOIL - 0.02,
            "shelf0": LAYOUT["Z_SHELF_1"], "shelf1": LAYOUT["Z_SHELF_2"], "shelf2": LAYOUT["Z_SHELF_3"]}
    zmin = defaultdict(lambda: 1e9)
    low_item = {}
    bad = []
    for it in items:
        lo, hi = world_aabb(it)
        z = zone(it.name)
        if z:
            if lo[2] < zmin[z]:
                zmin[z], low_item[z] = float(lo[2]), it.name
            if lo[2] < surf[z] - 0.0015:
                bad.append((it.name, z, round(float(lo[2] - surf[z]), 4)))
        if hi[0] > LAYOUT["INNER_X_MAX"] + 1e-6 and z != "soil":  # sidewalk planters live outside the shell
            bad.append((it.name, "past right wall", round(float(hi[0]), 4)))
    print("items", len(items))
    for z in sorted(zmin):
        print(f"{z:7s} surface={surf[z]:.3f} lowest={zmin[z]:.4f} ({zmin[z] - surf[z]:+.4f}) by {low_item[z]}")
    print("violations (>1.5mm below contact surface / past wall):", len(bad))
    for b in bad[:60]:
        print("  ", b)
    kinds = defaultdict(int)
    for it in items:
        kinds[it.kind] += 1
    print(dict(kinds))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
