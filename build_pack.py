"""Fast builder for the Grayscale Glowstone Minecraft resource pack."""

from __future__ import annotations

import argparse
import json
import time
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE = ROOT / "glowstone.png"
PACK_DIR = ROOT / "Grayscale Glowstone"
ZIP_PATH = ROOT / "§7§lGrayscale §6§lGlowstone.zip"

PACK_MCMETA = {
    "pack": {
        "pack_format": 18,
        "supported_formats": [18, 64],
        "min_format": 18,
        "max_format": 9999,
        "description": "\u00a77Dark grayscale glowstone\n\u00a77by \u00a7f\u00a7lKessudMC \u00a78| \u00a761.8.8-26.4.1+",
    }
}


def make_dark_grayscale(image: Image.Image, gamma: float, scale: float) -> Image.Image:
    """Convert RGBA texture to darkened perceptual grayscale while preserving alpha."""
    rgba = image.convert("RGBA")
    lut = [min(255, max(0, round(255 * ((i / 255.0) ** gamma) * scale))) for i in range(256)]
    dark_l = rgba.convert("L").point(lut)
    return Image.merge("RGBA", (dark_l, dark_l, dark_l, rgba.getchannel("A")))


def make_split_icon(normal: Image.Image, gray: Image.Image, size: int = 128) -> Image.Image:
    """Create a split pack.png: left half normal glowstone, right half grayscale glowstone."""
    half = size // 2
    left_up = normal.convert("RGBA").resize((size, size), Image.Resampling.NEAREST)
    right_up = gray.convert("RGBA").resize((size, size), Image.Resampling.NEAREST)

    icon = left_up.copy()
    icon.paste(right_up.crop((half, 0, size, size)), (half, 0))

    draw = ImageDraw.Draw(icon)
    draw.rectangle([half - 1, 0, half, size - 1], fill=(24, 24, 24, 255))
    draw.rectangle([0, 0, size - 1, size - 1], outline=(24, 24, 24, 255), width=2)
    return icon


def build_pack(source: Path, gamma: float, scale: float, icon_size: int) -> None:
    """Build unpacked resource pack directory and ready-to-use .zip archive."""
    start = time.perf_counter()
    if not source.is_file():
        raise FileNotFoundError(f"Source texture not found: {source}")

    orig = Image.open(source).convert("RGBA")
    gray = make_dark_grayscale(orig, gamma=gamma, scale=scale)
    icon = make_split_icon(orig, gray, size=icon_size)

    blocks_dir = PACK_DIR / "assets" / "minecraft" / "textures" / "blocks"
    block_dir = PACK_DIR / "assets" / "minecraft" / "textures" / "block"
    blocks_dir.mkdir(parents=True, exist_ok=True)
    block_dir.mkdir(parents=True, exist_ok=True)

    gray.save(blocks_dir / "glowstone.png", format="PNG")
    gray.save(block_dir / "glowstone.png", format="PNG")
    icon.save(PACK_DIR / "pack.png", format="PNG")

    mcmeta_text = json.dumps(PACK_MCMETA, indent=2, ensure_ascii=True) + "\n"
    (PACK_DIR / "pack.mcmeta").write_text(mcmeta_text, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for file_path in sorted(PACK_DIR.rglob("*")):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(PACK_DIR).as_posix())

    elapsed_ms = (time.perf_counter() - start) * 1000
    print(f"Built {ZIP_PATH.name} in {elapsed_ms:.1f} ms (gamma={gamma}, scale={scale})")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the Grayscale Glowstone resource pack.")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="Path to source glowstone.png")
    parser.add_argument("--gamma", type=float, default=1.35, help="Gamma curve (>1 darkens shadows/midtones)")
    parser.add_argument("--scale", type=float, default=0.72, help="Brightness scale (0..1; lower is darker)")
    parser.add_argument("--icon-size", type=int, default=128, help="Square pack.png dimension in pixels")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    build_pack(args.source, gamma=args.gamma, scale=args.scale, icon_size=args.icon_size)
