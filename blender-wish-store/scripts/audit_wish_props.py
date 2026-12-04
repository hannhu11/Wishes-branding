"""Audit wish_props_spec: conservative world AABBs -> contact-surface (no float / no sink) report."""
import itertools
import math
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wish_props_spec as W  # noqa: E402
from scene_types import LAYOUT  # noqa: E402


def local_box(it):
    p, k = it.params, it.kind
    if k in ("box", "rounded_box"):
        s = p["size"]
        return [(-s[0] / 2, s[0] / 2), (-s[1] / 2, s[1] / 2), (-s[2] / 2, s[2] / 2)]
    if k == "cylinder":
        r = max(p["radius"], p["radius_top"])
        return [(-r, r), (-r, r), (-p["height"] / 2, p["height"] / 2)]
    if k == "sphere":
        r = p["radius"]
        return [(-r, r)] * 3
    if k == "dome":
        r = p["radius"]
        return [(-r, r), (-r, r), (0, r)]
    if k == "torus":
        R, r = p["major_radius"], p["minor_radius"]
        return [(-R - r, R + r), (-R - r, R + r), (-r, r)]
    if k == "prism_poly":
        xs = [q[0] for q in p["points"]]
        ys = [q[1] for q in p["points"]]
        return [(min(xs), max(xs)), (min(ys), max(ys)), (-p["depth"] / 2, p["depth"] / 2)]
    if k == "tube_curve":
        r = max(p["radius"], p.get("radius_end", 0))
        P = p["points"]
        return [(min(q[i] for q in P) - r, max(q[i] for q in P) + r) for i in range(3)]
    raise ValueError(k)


def world_aabb(it):
    lb = local_box(it)
    M = W._mat(it.rot_deg)
    lo, hi = [1e9] * 3, [-1e9] * 3
    for c in itertools.product(*lb):
        c = [c[i] * it.scale[i] for i in range(3)]
        w = [sum(M[i][k] * c[k] for k in range(3)) + it.loc[i] for i in range(3)]
        for i in range(3):
            lo[i], hi[i] = min(lo[i], w[i]), max(hi[i], w[i])
    return lo, hi


def zone(name):
    for pre, key in (("win_", "win"), ("mid_", "mid"), ("vit_", "vit"), ("pos_", "ctr"), ("loy_", "ctr"),
                     ("jar_", "ctr"), ("cnt_", "ctr"), ("tbl", "tbl"), ("pillow", "seat")):
        if name.startswith(pre):
            return key
    m = re.match(r"shf(\d)_(\d)", name)
    if m:
        return "shelf%s" % m.group(2)
    return None


def main():
    items = W.build_prop_items()
    surf = {"win": LAYOUT["Z_WINDOW_PLINTH"], "vit": LAYOUT["Z_VITRINE_BOTTOM"], "mid": LAYOUT["Z_VITRINE_MID"],
            "ctr": LAYOUT["Z_COUNTER_TOP"], "tbl": LAYOUT["Z_TABLE_TOP"], "seat": LAYOUT["Z_BANQUETTE_SEAT"],
            "shelf0": LAYOUT["Z_SHELF_1"], "shelf1": LAYOUT["Z_SHELF_2"], "shelf2": LAYOUT["Z_SHELF_3"]}
    zmin = defaultdict(lambda: 1e9)
    low_item = {}
    bad = []
    gx = [1e9, -1e9]
    for it in items:
        lo, hi = world_aabb(it)
        z = zone(it.name)
        if z:
            if lo[2] < zmin[z]:
                zmin[z], low_item[z] = lo[2], it.name
            if lo[2] < surf[z] - 0.0015:
                bad.append((it.name, z, round(lo[2] - surf[z], 4)))
        if hi[0] > LAYOUT["INNER_X_MAX"] + 1e-6:
            bad.append((it.name, "past right wall", round(hi[0], 4)))
    print("items", len(items))
    for z in sorted(zmin):
        print(f"{z:7s} surface={surf[z]:.3f} lowest={zmin[z]:.4f} ({zmin[z]-surf[z]:+.4f}) by {low_item[z]}")
    print("violations (>1.5mm below contact surface / past wall):", len(bad))
    for b in bad[:60]:
        print("  ", b)
    kinds = defaultdict(int)
    for it in items:
        kinds[it.kind] += 1
    print(dict(kinds))


if __name__ == "__main__":
    main()
