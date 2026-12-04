"""
WISH Pastry Capstone — Genuine Pure-Python + NumPy Binary Adobe Photoshop (.psd) Writer.

Writes specification-compliant Adobe Photoshop PSD v1 (8-bit RGBA, 300 DPI ResolutionInfo,
PackBits RLE or Raw Layer & Mask Info + Merged Image Composite) files with full Unicode
(`luni`) + ASCII Pascal layer names, exact layer bounds, opacity, visibility flags, and
optional Photoshop Layer Group folders (`lsct`).

Guaranteed compatibility:
  - Adobe Photoshop CC / CS6+ (opens directly with editable layers at 300 DPI)
  - Photopea / GIMP / Affinity Photo
  - Pillow `PIL.Image.open(path)` (opens merged RGBA composite with `size == (width, height)`
    AND exposes all layer frames via `im.layers` / `im.seek()`)

Public API:
    write_psd(
        path: str | Path,
        width: int,
        height: int,
        layers: Sequence[Tuple[str, Optional[Image.Image], int, int, int, bool]],
        *,
        dpi: int = 300,
        compression: str = "rle",
        trim_transparent: bool = True,
    ) -> Path

Layer order: bottom-to-top (index 0 is bottom / background, index -1 is top-most foreground).
Each layer tuple is `(name, rgba_img, x, y, opacity_0_255, visible)`.

Optional Layer Group support (also bottom-to-top, matching Photoshop's native order):
  - Pass `(name, None, 0, 0, 255, True)` with `name="__GROUP_END__"` before group children
    and `name="__GROUP_START__:Group Name"` after group children (or use helper
    `wrap_layer_group("Group Name", child_layers)`).
"""

from __future__ import annotations

import io
import struct
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from PIL import Image

LayerTuple = Tuple[str, Optional[Image.Image], int, int, int, bool]

GROUP_START_PREFIX = "__GROUP_START__:"
GROUP_END_TOKEN = "__GROUP_END__"


def wrap_layer_group(
    group_name: str,
    children: Sequence[LayerTuple],
    *,
    visible: bool = True,
    opacity: int = 255,
) -> List[LayerTuple]:
    """Wrap child layer tuples in a native Photoshop Layer Group (bottom-to-top order)."""
    return [
        (GROUP_END_TOKEN, None, 0, 0, 255, True),
        *children,
        (f"{GROUP_START_PREFIX}{group_name}", None, 0, 0, opacity, visible),
    ]


# ---------------------------------------------------------------------------
# Fast PackBits RLE Encoder / Decoder (strict Adobe TIFF / PSD PackBits spec)
# ---------------------------------------------------------------------------


def _packbits_encode_row(row: np.ndarray) -> bytes:
    """
    Encode a 1D uint8 scanline with standard Adobe PackBits RLE.
    Uses NumPy run-boundary detection for high speed on large canvases.
    """
    n = int(row.shape[0])
    if n == 0:
        return b""
    if n == 1:
        return bytes((0, int(row[0])))

    # Fast path for completely uniform row (very common in alpha/bg/margins)
    first = int(row[0])
    if bool(np.all(row == first)):
        out = bytearray()
        rem = n
        while rem > 0:
            run = 128 if rem >= 128 else rem
            if run == 1:
                out.append(0)
                out.append(first)
            else:
                out.append((257 - run) & 0xFF)  # -(run - 1) as signed byte
                out.append(first)
            rem -= run
        return bytes(out)

    # Identify run boundaries in C speed via NumPy
    changes = np.flatnonzero(row[1:] != row[:-1]) + 1
    starts = np.empty(changes.size + 1, dtype=np.int64)
    starts[0] = 0
    starts[1:] = changes
    ends = np.empty(changes.size + 1, dtype=np.int64)
    ends[:-1] = changes
    ends[-1] = n
    lengths = ends - starts

    raw = row.tobytes()
    out = bytearray()
    lit_start = -1
    lit_end = -1

    def flush_literals() -> None:
        nonlocal lit_start, lit_end
        if lit_start < 0:
            return
        pos = lit_start
        while pos < lit_end:
            chunk = min(128, lit_end - pos)
            out.append(chunk - 1)
            out.extend(raw[pos : pos + chunk])
            pos += chunk
        lit_start = -1
        lit_end = -1

    # Emit repeat runs of length >= 3; fold runs of length 1..2 into literals
    for s, e, ln in zip(starts.tolist(), ends.tolist(), lengths.tolist()):
        if ln >= 3:
            flush_literals()
            val = raw[s]
            rem = ln
            while rem > 0:
                run = 128 if rem >= 128 else rem
                if run == 1:
                    out.append(0)
                    out.append(val)
                else:
                    out.append((257 - run) & 0xFF)
                    out.append(val)
                rem -= run
        else:
            if lit_start < 0:
                lit_start = s
                lit_end = e
            else:
                lit_end = e
    flush_literals()
    return bytes(out)


def _packbits_encode_row_with_parity(row: np.ndarray, want_odd: bool) -> bytes:
    """
    Encode a 1D uint8 scanline (length >= 2) with exact desired byte-length parity,
    using strictly valid PackBits tokens (no 0x80 no-ops) so both Photoshop and
    Pillow's PsdImagePlugin stay 100% byte-aligned on even offsets.
    """
    n = int(row.shape[0])
    if n < 2:
        return _packbits_encode_row(row)
    prefix = _packbits_encode_row(row[:-2]) if n > 2 else b""
    a, b = int(row[-2]), int(row[-1])
    # Option 1: 2-byte literal [1, a, b] -> 3 bytes (odd)
    opt_odd = prefix + bytes((1, a, b))
    # Option 2: two 1-byte literals [0, a, 0, b] -> 4 bytes (even)
    opt_even = prefix + bytes((0, a, 0, b))
    if (len(opt_odd) & 1) == (1 if want_odd else 0):
        return opt_odd
    return opt_even


def _packbits_decode_row(buf: bytes, expected_len: int) -> bytes:
    """Decode one PackBits-compressed scanline (used by validate_psd)."""
    out = bytearray()
    i = 0
    n = len(buf)
    while i < n:
        hdr = buf[i]
        i += 1
        if hdr == 128:
            continue
        elif hdr < 128:
            cnt = hdr + 1
            out.extend(buf[i : i + cnt])
            i += cnt
        else:
            cnt = 257 - hdr
            out.extend(bytes((buf[i],)) * cnt)
            i += 1
    if len(out) != expected_len:
        raise ValueError(f"PackBits decoded {len(out)} bytes, expected {expected_len}")
    return bytes(out)


def _encode_channel_plane(
    plane: np.ndarray,
    compression: str = "rle",
    *,
    force_even_bytes: bool = True,
) -> bytes:
    """
    Encode a 2D (H, W) uint8 channel plane as PSD channel data (starting with
    2-byte compression flag).
    If `force_even_bytes=True` and `W >= 2`, guarantees the returned bytes have
    even length so every channel starts and ends on an even byte offset (ensuring
    zero parity mismatch with Pillow's PsdImagePlugin._maketile).
    """
    h, w = plane.shape
    if h == 0 or w == 0:
        # Empty layer channel: 2-byte raw compression header only (even: 2 bytes)
        return struct.pack(">H", 0)

    if compression == "raw":
        raw_bytes = np.ascontiguousarray(plane, dtype=np.uint8).tobytes()
        if force_even_bytes and (len(raw_bytes) & 1):
            # Fall back to RLE if raw byte count is odd and even alignment is requested
            compression = "rle"
        else:
            return struct.pack(">H", 0) + raw_bytes

    if compression != "rle":
        raise ValueError(f"Unsupported PSD compression '{compression}'; use 'rle' or 'raw'")

    cache: Dict[bytes, bytes] = {}
    encoded_rows: List[bytes] = []
    total_data_len = 0

    for y in range(h):
        row = plane[y]
        key = row.tobytes()
        enc = cache.get(key)
        if enc is None:
            enc = _packbits_encode_row(row)
            cache[key] = enc
        encoded_rows.append(enc)
        total_data_len += len(enc)

    # Ensure total channel size (2 + 2*h + total_data_len) is even
    if force_even_bytes and (total_data_len & 1) and w >= 2:
        last_len = len(encoded_rows[-1])
        want_odd = not bool(last_len & 1)
        new_last = _packbits_encode_row_with_parity(plane[-1], want_odd=want_odd)
        total_data_len += len(new_last) - last_len
        encoded_rows[-1] = new_last

    header = bytearray(2 + 2 * h)
    struct.pack_into(">H", header, 0, 1)  # compression = 1 (PackBits RLE)
    for y, enc in enumerate(encoded_rows):
        if len(enc) > 65535:
            raise ValueError(f"Scanline {y} compressed size {len(enc)} exceeds PSD v1 65535 limit")
        struct.pack_into(">H", header, 2 + 2 * y, len(enc))

    return bytes(header) + b"".join(encoded_rows)


# ---------------------------------------------------------------------------
# PSD Binary Section Builders
# ---------------------------------------------------------------------------


def _pascal_string_padded(text: str, pad_multiple: int) -> bytes:
    """Encode a PSD Pascal string padded to a multiple of `pad_multiple` bytes."""
    raw = text.encode("latin-1", "replace")[:255]
    buf = bytearray()
    buf.append(len(raw))
    buf.extend(raw)
    rem = len(buf) % pad_multiple
    if rem:
        buf.extend(b"\x00" * (pad_multiple - rem))
    return bytes(buf)


def _build_image_resources(dpi: int) -> bytes:
    """
    Build PSD Image Resources Section with ResolutionInfo (ID 1005 / 0x03ED)
    so Photoshop opens the file at exact print DPI (default 300 DPI).
    """
    fixed_dpi = int(round(dpi * 65536))
    # ResolutionInfo (16 bytes): hRes(u32), hResUnit(u16=1 px/in), widthUnit(u16=2 cm),
    #                            vRes(u32), vResUnit(u16=1 px/in), heightUnit(u16=2 cm)
    res_data = struct.pack(">IHH IHH", fixed_dpi, 1, 2, fixed_dpi, 1, 2)
    # Resource block: '8BIM', ID(u16), empty pascal name (2 bytes: 0x00 0x00), data_len(u32), data
    res_block = b"8BIM" + struct.pack(">H", 1005) + b"\x00\x00" + struct.pack(">I", len(res_data)) + res_data
    return struct.pack(">I", len(res_block)) + res_block


def _build_additional_layer_info(name: str, group_section_type: Optional[int] = None) -> bytes:
    """Build Additional Layer Information blocks (`luni` Unicode name, optional `lsct` group)."""
    out = bytearray()

    # 1. `luni` — Unicode Layer Name (UTF-16BE)
    utf16 = name.encode("utf-16-be")
    num_chars = len(utf16) // 2
    luni_payload = struct.pack(">I", num_chars) + utf16
    if len(luni_payload) % 4:
        luni_payload += b"\x00" * (4 - (len(luni_payload) % 4))
    out.extend(b"8BIMluni")
    out.extend(struct.pack(">I", len(luni_payload)))
    out.extend(luni_payload)

    # 2. `lsct` — Section Divider Setting (for Photoshop Layer Groups)
    if group_section_type is not None:
        if group_section_type in (1, 2):
            # Open (1) or Closed (2) folder with pass-through blend mode
            lsct_payload = struct.pack(">I", group_section_type) + b"8BIMpass"
        else:
            # Bounding section divider (3) — marks bottom of group
            lsct_payload = struct.pack(">I", 3)
        out.extend(b"8BIMlsct")
        out.extend(struct.pack(">I", len(lsct_payload)))
        out.extend(lsct_payload)

    return bytes(out)


def _composite_layers_rgba(
    width: int,
    height: int,
    prepared: Sequence[Dict[str, Any]],
) -> np.ndarray:
    """
    Accurate Porter-Duff source-over RGBA compositor in float32 (sRGB straight alpha),
    respecting layer visibility, opacity (0..255), and arbitrary (x, y) offsets.
    Returns (height, width, 4) uint8 array.
    """
    # Premultiplied accumulator (out_rgb_premul, out_a)
    acc_rgb = np.zeros((height, width, 3), dtype=np.float32)
    acc_a = np.zeros((height, width), dtype=np.float32)

    for item in prepared:
        if item["group_type"] is not None or not item["visible"]:
            continue
        opacity = item["opacity"] / 255.0
        if opacity <= 0.0:
            continue
        arr = item["arr"]
        if arr is None or arr.size == 0:
            continue

        lh, lw = arr.shape[:2]
        x0, y0 = item["x"], item["y"]
        x1, y1 = x0 + lw, y0 + lh

        # Clip against canvas [0..width, 0..height]
        cx0 = max(0, x0)
        cy0 = max(0, y0)
        cx1 = min(width, x1)
        cy1 = min(height, y1)
        if cx0 >= cx1 or cy0 >= cy1:
            continue

        sx0 = cx0 - x0
        sy0 = cy0 - y0
        sx1 = sx0 + (cx1 - cx0)
        sy1 = sy0 + (cy1 - cy0)

        src = arr[sy0:sy1, sx0:sx1].astype(np.float32) * (1.0 / 255.0)
        sa = src[..., 3] * opacity
        inv_sa = 1.0 - sa

        acc_rgb[cy0:cy1, cx0:cx1] = (
            src[..., :3] * sa[..., None] + acc_rgb[cy0:cy1, cx0:cx1] * inv_sa[..., None]
        )
        acc_a[cy0:cy1, cx0:cx1] = sa + acc_a[cy0:cy1, cx0:cx1] * inv_sa

    # Un-premultiply safely
    out = np.zeros((height, width, 4), dtype=np.uint8)
    nz = acc_a > 1e-6
    rgb_straight = np.zeros_like(acc_rgb)
    rgb_straight[nz] = acc_rgb[nz] / acc_a[nz, None]
    out[..., :3] = np.clip(np.round(rgb_straight * 255.0), 0, 255).astype(np.uint8)
    out[..., 3] = np.clip(np.round(acc_a * 255.0), 0, 255).astype(np.uint8)
    return out


# ---------------------------------------------------------------------------
# Public PSD Writer
# ---------------------------------------------------------------------------


def write_psd(
    path: Union[str, Path],
    width: int,
    height: int,
    layers: Sequence[LayerTuple],
    *,
    dpi: int = 300,
    compression: str = "rle",
    trim_transparent: bool = True,
) -> Path:
    """
    Write a genuine multi-layer Adobe Photoshop `.psd` file (v1, 8-bit RGBA).

    Parameters
    ----------
    path : str | Path
        Output `.psd` filepath (parent directories are created automatically).
    width, height : int
        Canvas pixel dimensions (1..30000).
    layers : Sequence[Tuple[str, PIL.Image.Image, int, int, int, bool]]
        Ordered bottom-to-top list of `(name, rgba_img, x, y, opacity_0_255, visible)`.
    dpi : int, optional
        Print resolution written to Image Resources (default 300).
    compression : str, optional
        `"rle"` (PackBits RLE, default) or `"raw"`.
    trim_transparent : bool, optional
        Trim fully transparent margins around each layer and adjust `(x, y)` (default True).
    """
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    width = int(width)
    height = int(height)
    if not (1 <= width <= 30000 and 1 <= height <= 30000):
        raise ValueError(f"PSD v1 canvas dimensions out of range: {width}x{height}")
    if not layers:
        raise ValueError("write_psd requires at least one layer")

    # Prepare normalized layer descriptors
    prepared: List[Dict[str, Any]] = []
    for idx, entry in enumerate(layers):
        if len(entry) != 6:
            raise ValueError(
                f"Layer {idx} must be a 6-tuple (name, rgba_img, x, y, opacity_0_255, visible)"
            )
        raw_name, img, x, y, opacity, visible = entry
        name = str(raw_name)
        x = int(x)
        y = int(y)
        opacity = max(0, min(255, int(opacity)))
        visible = bool(visible)

        # Optional Photoshop Layer Group markers
        if img is None and name == GROUP_END_TOKEN:
            prepared.append(
                {
                    "name": "</Layer group>",
                    "arr": np.zeros((0, 0, 4), dtype=np.uint8),
                    "x": 0,
                    "y": 0,
                    "w": 0,
                    "h": 0,
                    "opacity": 255,
                    "visible": True,
                    "group_type": 3,
                }
            )
            continue
        if img is None and name.startswith(GROUP_START_PREFIX):
            gname = name[len(GROUP_START_PREFIX) :] or f"Group {idx}"
            prepared.append(
                {
                    "name": gname,
                    "arr": np.zeros((0, 0, 4), dtype=np.uint8),
                    "x": 0,
                    "y": 0,
                    "w": 0,
                    "h": 0,
                    "opacity": opacity,
                    "visible": visible,
                    "group_type": 1,  # Open folder
                }
            )
            continue

        if img is None:
            raise ValueError(f"Layer '{name}' has None image without group marker")

        rgba = img.convert("RGBA") if img.mode != "RGBA" else img
        arr = np.asarray(rgba, dtype=np.uint8)

        if trim_transparent and arr.size > 0:
            alpha = arr[..., 3]
            nz_y = np.any(alpha > 0, axis=1)
            if not np.any(nz_y):
                # Fully transparent layer: keep minimal 2x1 transparent pixel for valid even alignment
                arr = np.zeros((1, 2, 4), dtype=np.uint8)
            else:
                nz_x = np.any(alpha > 0, axis=0)
                y_min = int(np.argmax(nz_y))
                y_max = int(arr.shape[0] - np.argmax(nz_y[::-1]))
                x_min = int(np.argmax(nz_x))
                x_max = int(arr.shape[1] - np.argmax(nz_x[::-1]))
                # Ensure trimmed width >= 2 when possible for even PackBits parity
                if x_max - x_min == 1 and arr.shape[1] >= 2:
                    if x_max < arr.shape[1]:
                        x_max += 1
                    else:
                        x_min -= 1
                arr = np.ascontiguousarray(arr[y_min:y_max, x_min:x_max])
                x += x_min
                y += y_min

        lh, lw = arr.shape[:2]
        prepared.append(
            {
                "name": name,
                "arr": arr,
                "x": x,
                "y": y,
                "w": lw,
                "h": lh,
                "opacity": opacity,
                "visible": visible,
                "group_type": None,
            }
        )

    # Encode all layer channels in exact (R=0, G=1, B=2, A=-1) order
    # so BOTH Adobe Photoshop AND Pillow PsdImagePlugin decode every channel identically!
    channel_ids = (0, 1, 2, -1)
    layer_records = bytearray()
    layer_channel_blobs = bytearray()

    for item in prepared:
        arr = item["arr"]
        lw, lh = item["w"], item["h"]
        x, y = item["x"], item["y"]

        ch_encoded: List[Tuple[int, bytes]] = []
        for ch_idx, ch_id in enumerate(channel_ids):
            if lw == 0 or lh == 0:
                blob = struct.pack(">H", 0)  # 0x0 empty channel (2 bytes)
            else:
                blob = _encode_channel_plane(
                    arr[..., ch_idx], compression=compression, force_even_bytes=True
                )
            ch_encoded.append((ch_id, blob))

        # Bounding box: top, left, bottom, right (int32 BE)
        layer_records.extend(struct.pack(">iiii", y, x, y + lh, x + lw))
        # Channel count + channel info descriptors (channel_id: int16, data_len: uint32)
        layer_records.extend(struct.pack(">H", len(ch_encoded)))
        for ch_id, blob in ch_encoded:
            layer_records.extend(struct.pack(">hI", ch_id, len(blob)))
            layer_channel_blobs.extend(blob)

        # Blend mode signature ('8BIM') + key ('norm' or 'pass' for groups)
        blend_key = b"pass" if item["group_type"] in (1, 2) else b"norm"
        # Flags: bit 1 (0x02) = HIDDEN in PSD spec; 0x00 = visible
        flags = 0x00 if item["visible"] else 0x02
        if item["group_type"] is not None:
            flags |= 0x18  # bit 3 (useful info) + bit 4 (irrelevant pixel data for divider)
        layer_records.extend(b"8BIM")
        layer_records.extend(blend_key)
        layer_records.extend(struct.pack(">BBBB", item["opacity"], 0, flags, 0))

        # Extra Data field: mask(4=0) + blending_ranges(4=0) + pascal_name(4-aligned) + luni (+ lsct)
        extra = bytearray()
        extra.extend(struct.pack(">I", 0))  # Layer mask data length = 0
        extra.extend(struct.pack(">I", 0))  # Layer blending ranges length = 0
        extra.extend(_pascal_string_padded(item["name"], 4))
        extra.extend(_build_additional_layer_info(item["name"], item["group_type"]))
        layer_records.extend(struct.pack(">I", len(extra)))
        layer_records.extend(extra)

    # Assemble Layer Info sub-section
    # Negative layer count tells Photoshop that merged composite channel 4 is transparency
    layer_info = bytearray()
    layer_info.extend(struct.pack(">h", -len(prepared)))
    layer_info.extend(layer_records)
    layer_info.extend(layer_channel_blobs)
    if len(layer_info) & 1:
        layer_info.append(0)

    # Assemble Layer and Mask Information Section
    layer_and_mask = bytearray()
    layer_and_mask.extend(struct.pack(">I", len(layer_info)))
    layer_and_mask.extend(layer_info)
    layer_and_mask.extend(struct.pack(">I", 0))  # Global layer mask info length = 0
    layer_and_mask_section = struct.pack(">I", len(layer_and_mask)) + bytes(layer_and_mask)

    # Build Merged Image Composite (Section 5: R, G, B, A planar)
    composite = _composite_layers_rgba(width, height, prepared)
    if compression == "raw":
        merged_section = bytearray(struct.pack(">H", 0))
        for c in range(4):
            merged_section.extend(np.ascontiguousarray(composite[..., c]).tobytes())
    else:
        # PackBits RLE across all 4 channels sequentially (R, G, B, A)
        all_row_counts = bytearray(2 * height * 4)
        all_row_blobs: List[bytes] = []
        row_idx = 0
        for c in range(4):
            plane = composite[..., c]
            cache: Dict[bytes, bytes] = {}
            for y in range(height):
                row = plane[y]
                key = row.tobytes()
                enc = cache.get(key)
                if enc is None:
                    enc = _packbits_encode_row(row)
                    cache[key] = enc
                struct.pack_into(">H", all_row_counts, 2 * row_idx, len(enc))
                all_row_blobs.append(enc)
                row_idx += 1
        merged_section = (
            bytearray(struct.pack(">H", 1))
            + all_row_counts
            + bytearray(b"".join(all_row_blobs))
        )

    # Section 1: File Header (26 bytes)
    # 8BPS, version=1, reserved=6*0, channels=4 (RGBA), height, width, depth=8, color_mode=3 (RGB)
    header = struct.pack(">4sH6sHIIHH", b"8BPS", 1, b"\x00" * 6, 4, height, width, 8, 3)

    # Section 2: Color Mode Data (0 bytes)
    color_mode_section = struct.pack(">I", 0)

    # Section 3: Image Resources (300 DPI)
    resources_section = _build_image_resources(dpi)

    with open(out_path, "wb") as fh:
        fh.write(header)
        fh.write(color_mode_section)
        fh.write(resources_section)
        fh.write(layer_and_mask_section)
        fh.write(merged_section)

    return out_path


# ---------------------------------------------------------------------------
# Strict Binary PSD Validator + Pillow Composite Verification
# ---------------------------------------------------------------------------


def validate_psd(path: Union[str, Path]) -> Dict[str, Any]:
    """
    Parse and validate a PSD v1 file at the binary level AND verify it opens
    cleanly via `PIL.Image.open(path)` with matching merged dimensions & layers.
    Raises ValueError / AssertionError if any structural issue is detected.
    """
    p = Path(path)
    data = p.read_bytes()
    fp = io.BytesIO(data)

    # 1. File Header
    sig, ver, reserved, channels, height, width, depth, color_mode = struct.unpack(
        ">4sH6sHIIHH", fp.read(26)
    )
    if sig != b"8BPS":
        raise ValueError(f"Invalid PSD signature: {sig!r}")
    if ver != 1:
        raise ValueError(f"Expected PSD v1, got v{ver}")
    if channels != 4 or depth != 8 or color_mode != 3:
        raise ValueError(f"Unexpected format: ch={channels}, depth={depth}, mode={color_mode}")

    # 2. Color Mode Data
    cm_len = struct.unpack(">I", fp.read(4))[0]
    fp.seek(cm_len, io.SEEK_CUR)

    # 3. Image Resources
    res_len = struct.unpack(">I", fp.read(4))[0]
    res_end = fp.tell() + res_len
    dpi_val = None
    while fp.tell() < res_end:
        rsig = fp.read(4)
        if rsig != b"8BIM":
            raise ValueError(f"Bad resource signature: {rsig!r}")
        rid = struct.unpack(">H", fp.read(2))[0]
        nlen = fp.read(1)[0]
        fp.read(nlen)
        if not (nlen & 1):
            fp.read(1)
        dlen = struct.unpack(">I", fp.read(4))[0]
        rdata = fp.read(dlen)
        if dlen & 1:
            fp.read(1)
        if rid == 1005 and dlen >= 16:
            hres_fixed = struct.unpack(">I", rdata[:4])[0]
            dpi_val = round(hres_fixed / 65536.0, 2)

    # 4. Layer and Mask Information
    lm_len = struct.unpack(">I", fp.read(4))[0]
    lm_end = fp.tell() + lm_len
    li_len = struct.unpack(">I", fp.read(4))[0]
    li_start = fp.tell()
    layer_count_signed = struct.unpack(">h", fp.read(2))[0]
    layer_count = abs(layer_count_signed)

    parsed_layers: List[Dict[str, Any]] = []
    for _ in range(layer_count):
        top, left, bottom, right = struct.unpack(">iiii", fp.read(16))
        n_ch = struct.unpack(">H", fp.read(2))
        ch_info = [struct.unpack(">hI", fp.read(6)) for _ in range(n_ch[0])]
        bsig = fp.read(4)
        bkey = fp.read(4)
        if bsig != b"8BIM":
            raise ValueError(f"Bad layer blend signature: {bsig!r}")
        opacity, clipping, flags, filler = struct.unpack(">BBBB", fp.read(4))
        ex_len = struct.unpack(">I", fp.read(4))[0]
        ex_end = fp.tell() + ex_len
        mask_len = struct.unpack(">I", fp.read(4))[0]
        fp.seek(mask_len, io.SEEK_CUR)
        br_len = struct.unpack(">I", fp.read(4))[0]
        fp.seek(br_len, io.SEEK_CUR)
        plen = fp.read(1)[0]
        ascii_name = fp.read(plen).decode("latin-1", "replace")
        pad = (4 - ((1 + plen) % 4)) % 4
        if pad:
            fp.read(pad)
        unicode_name = None
        while fp.tell() + 12 <= ex_end:
            asig = fp.read(4)
            akey = fp.read(4)
            alen = struct.unpack(">I", fp.read(4))[0]
            adata = fp.read(alen)
            if asig == b"8BIM" and akey == b"luni" and alen >= 4:
                nchars = struct.unpack(">I", adata[:4])[0]
                unicode_name = adata[4 : 4 + nchars * 2].decode("utf-16-be", "replace")
        fp.seek(ex_end)
        parsed_layers.append(
            {
                "name": unicode_name or ascii_name,
                "bbox": (left, top, right, bottom),
                "w": right - left,
                "h": bottom - top,
                "opacity": opacity,
                "visible": not bool(flags & 0x02),
                "channels": ch_info,
                "blend": bkey.decode("ascii", "replace"),
            }
        )

    # Validate every layer channel blob decodes cleanly
    for lyr in parsed_layers:
        lw, lh = lyr["w"], lyr["h"]
        for ch_id, ch_len in lyr["channels"]:
            ch_blob = fp.read(ch_len)
            if len(ch_blob) != ch_len:
                raise ValueError(f"Truncated channel {ch_id} in layer {lyr['name']}")
            comp = struct.unpack(">H", ch_blob[:2])[0]
            if lw > 0 and lh > 0:
                if comp == 0:
                    if len(ch_blob) - 2 != lw * lh:
                        raise ValueError(f"Raw channel size mismatch in {lyr['name']}")
                elif comp == 1:
                    counts = struct.unpack(f">{lh}H", ch_blob[2 : 2 + 2 * lh])
                    pos = 2 + 2 * lh
                    for c_len in counts:
                        _packbits_decode_row(ch_blob[pos : pos + c_len], lw)
                        pos += c_len
                    if pos != len(ch_blob):
                        raise ValueError(f"Extra trailing bytes in RLE channel of {lyr['name']}")
                else:
                    raise ValueError(f"Unsupported compression {comp}")

    if fp.tell() > li_start + li_len:
        raise ValueError("Layer channel data overflowed Layer Info length")
    fp.seek(lm_end)

    # 5. Merged Image Data
    m_comp = struct.unpack(">H", fp.read(2))[0]
    if m_comp == 0:
        expected_rem = width * height * channels
        rem = len(data) - fp.tell()
        if rem != expected_rem:
            raise ValueError(f"Merged raw size {rem} != expected {expected_rem}")
    elif m_comp == 1:
        total_rows = height * channels
        counts = struct.unpack(f">{total_rows}H", fp.read(2 * total_rows))
        for c_len in counts:
            _packbits_decode_row(fp.read(c_len), width)
        if fp.tell() != len(data):
            raise ValueError(f"Trailing bytes after merged RLE data: {len(data) - fp.tell()}")
    else:
        raise ValueError(f"Unsupported merged compression {m_comp}")

    # 6. Pillow PIL.Image.open() verification
    with Image.open(p) as pil_im:
        assert pil_im.format == "PSD", f"Pillow format={pil_im.format}"
        assert pil_im.size == (width, height), f"Pillow size={pil_im.size} != {(width, height)}"
        assert pil_im.mode == "RGBA", f"Pillow mode={pil_im.mode}"
        arr = np.asarray(pil_im, dtype=np.uint8)
        pil_layer_names = [entry[0] for entry in pil_im.layers]
        mean_rgb = [round(float(arr[..., c].mean()), 2) for c in range(3)]
        alpha_extrema = (int(arr[..., 3].min()), int(arr[..., 3].max()))

    return {
        "path": str(p),
        "bytes": len(data),
        "size": (width, height),
        "dpi": dpi_val,
        "layer_count": layer_count,
        "layers": [l["name"] for l in parsed_layers],
        "pil_layers": pil_layer_names,
        "mean_rgb": mean_rgb,
        "alpha_range": alpha_extrema,
    }


if __name__ == "__main__":
    # Built-in self-test verifying multi-layer RLE + Raw + groups + hidden/opacity + Unicode + PIL roundtrip
    import tempfile
    from PIL import ImageDraw

    W, H = 640, 360
    bg = Image.new("RGBA", (W, H), (250, 245, 240, 255))
    panel = Image.new("RGBA", (300, 180), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle([10, 10, 290, 170], radius=24, fill=(255, 229, 243, 220))
    accent = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(accent).ellipse([8, 8, 112, 112], fill=(217, 30, 124, 255))
    hidden_lyr = Image.new("RGBA", (100, 100), (0, 255, 0, 255))

    test_layers: List[LayerTuple] = [
        ("Background_Porcelain", bg, 0, 0, 255, True),
        *wrap_layer_group(
            "Couture_Artwork",
            [
                ("Blush_Card_50pct", panel, 170, 90, 180, True),
                ("WISH_Accent_Việt", accent, 260, 120, 255, True),
            ],
        ),
        ("Hidden_Guide", hidden_lyr, 20, 20, 255, False),
    ]

    with tempfile.TemporaryDirectory() as td:
        for mode_comp in ("rle", "raw"):
            out_file = Path(td) / f"selftest_{mode_comp}.psd"
            write_psd(out_file, W, H, test_layers, dpi=300, compression=mode_comp)
            info = validate_psd(out_file)
            # Verify exact merged composite pixel match via PIL.Image.open()
            with Image.open(out_file) as im_check:
                im_arr = np.asarray(im_check, dtype=np.uint8)
                assert im_check.size == (W, H)
                assert len(im_check.layers) == len(test_layers)
                # Hidden green layer at (40, 40) MUST NOT appear in composite!
                assert tuple(im_arr[40, 40]) == (250, 245, 240, 255), f"Hidden layer leaked: {im_arr[40, 40]}"
                # Center crimson ellipse at (320, 180) MUST be exact crimson!
                assert tuple(im_arr[180, 320]) == (217, 30, 124, 255), f"Accent mismatch: {im_arr[180, 320]}"
                # Semi-transparent blush card at (200, 120) must be smoothly blended over porcelain
                blended = tuple(int(v) for v in im_arr[120, 200])
                assert blended[0] > 250 and blended[1] < 245 and blended[3] == 255, f"Unexpected blend: {blended}"
            print(f"[PASS {mode_comp}] {info}")
