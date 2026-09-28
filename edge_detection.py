"""Sobel edge detection implemented with numpy + Pillow (no OpenCV).

Public API:
    sobel_edge_detection(image_bytes: bytes) -> bytes

CLI:
    python edge_detection.py input.png output.png
"""

from __future__ import annotations

import io
import sys

import numpy as np
from PIL import Image, UnidentifiedImageError

__all__ = ["sobel_edge_detection"]

# Separable kernels.
_SMOOTH = np.array([1.0, 2.0, 1.0], dtype=np.float32)   # Sobel smoothing part
_DERIV = np.array([-1.0, 0.0, 1.0], dtype=np.float32)   # Sobel derivative part
_GAUSS5 = np.array([1.0, 4.0, 6.0, 4.0, 1.0], dtype=np.float32) / 16.0  # light blur


def _conv1d(img: np.ndarray, kernel: np.ndarray, axis: int) -> np.ndarray:
    """Correlate a 2-D array with a 1-D kernel along `axis` (edge-replicated
    borders). Vectorized: one shifted-slice multiply-add per kernel tap."""
    r = len(kernel) // 2
    pad = [(0, 0), (0, 0)]
    pad[axis] = (r, r)
    padded = np.pad(img, pad, mode="edge")
    n = img.shape[axis]
    out = np.zeros_like(img, dtype=np.float32)
    for i, k in enumerate(kernel):
        if k == 0:
            continue
        sl = [slice(None), slice(None)]
        sl[axis] = slice(i, i + n)
        out += k * padded[tuple(sl)]
    return out


def _to_grayscale(img: Image.Image) -> np.ndarray:
    """Convert any PIL image mode to a float32 luminance array.
    Transparent regions are composited onto white so hidden RGB values in
    fully transparent pixels don't produce spurious edges."""
    if img.mode == "P":
        img = img.convert("RGBA" if "transparency" in img.info else "RGB")
    if img.mode in ("RGBA", "LA", "PA") or (img.mode == "RGBa"):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        img = Image.alpha_composite(bg, rgba)
    if img.mode in ("I", "I;16", "I;16B", "I;16L", "F"):
        arr = np.asarray(img.convert("F"), dtype=np.float32)
        lo, hi = float(arr.min()), float(arr.max())
        return (arr - lo) * (255.0 / (hi - lo)) if hi > lo else np.zeros_like(arr)
    return np.asarray(img.convert("L"), dtype=np.float32)


def _sobel_magnitude(gray: np.ndarray, blur: bool = True) -> np.ndarray:
    if blur:
        gray = _conv1d(_conv1d(gray, _GAUSS5, axis=0), _GAUSS5, axis=1)
    gx = _conv1d(_conv1d(gray, _SMOOTH, axis=0), _DERIV, axis=1)
    gy = _conv1d(_conv1d(gray, _SMOOTH, axis=1), _DERIV, axis=0)
    return np.hypot(gx, gy)


def sobel_edge_detection(image_bytes: bytes) -> bytes:
    """Run Sobel edge detection on an encoded image.

    Args:
        image_bytes: raw bytes of an image file (PNG, JPEG, GIF, BMP, WebP...),
            any mode (RGB, RGBA, palette, grayscale, ...).

    Returns:
        PNG-encoded bytes of an 8-bit grayscale ("L") image containing the
        Sobel gradient magnitude normalized to 0-255, with the same width and
        height as the input.

    Raises:
        ValueError: if the bytes cannot be decoded as an image.
    """
    if not isinstance(image_bytes, (bytes, bytearray, memoryview)):
        raise ValueError("image_bytes must be a bytes-like object")
    if len(image_bytes) == 0:
        raise ValueError("Empty input: no image data provided")
    try:
        img = Image.open(io.BytesIO(bytes(image_bytes)))
        img.load()
    except UnidentifiedImageError as exc:
        raise ValueError(
            "Could not decode image data: not a recognized image format"
        ) from exc
    except (OSError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError(f"Could not decode image data: {exc}") from exc

    gray = _to_grayscale(img)
    mag = _sobel_magnitude(gray)

    peak = float(mag.max())
    if peak > 0:
        mag *= 255.0 / peak
    out = np.clip(np.rint(mag), 0, 255).astype(np.uint8)

    buf = io.BytesIO()
    Image.fromarray(out).save(buf, format="PNG")
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("Usage: python edge_detection.py input_image output.png", file=sys.stderr)
        return 2
    src, dst = argv
    try:
        with open(src, "rb") as f:
            data = f.read()
        result = sobel_edge_detection(data)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    with open(dst, "wb") as f:
        f.write(result)
    print(f"Wrote edge image to {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
