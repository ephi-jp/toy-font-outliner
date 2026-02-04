from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Dict, Tuple

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection, TTFont


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render glyph outlines from a TTC font file to an SVG document.",
    )
    parser.add_argument(
        "-f", "--font-file", required=True, help="Path to the .ttc file"
    )
    parser.add_argument(
        "-i",
        "--ttf-index",
        required=True,
        type=int,
        help="Index of the TrueType font inside the collection",
    )
    parser.add_argument(
        "-o",
        "--out-file",
        default="output.svg",
        help="Where to write the generated SVG (default: output.svg)",
    )
    parser.add_argument(
        "-t", "--text", required=True, help="Text that will be outlined"
    )
    parser.add_argument(
        "-k",
        "--kerning",
        action="store_true",
        help="Enable kerning data while placing glyphs",
    )
    return parser.parse_args()


def load_font(font_path: Path, ttf_index: int) -> tuple[TTCollection, TTFont]:
    if ttf_index < 0:
        msg = f"TTF index must be >= 0 (got {ttf_index})"
        raise ValueError(msg)

    collection = TTCollection(str(font_path))
    try:
        font = collection.fonts[ttf_index]
    except IndexError as error:
        collection.close()
        msg = f"Font index {ttf_index} is not available in {font_path}"
        raise ValueError(msg) from error

    return collection, font


def build_kerning_pairs(font: TTFont) -> Dict[Tuple[str, str], int]:
    if "kern" not in font:
        return {}

    pairs: Dict[Tuple[str, str], int] = {}
    for subtable in font["kern"].kernTables:
        if not getattr(subtable, "horizontal", False):
            continue
        pairs.update(subtable.kernTable)
    return pairs


def resolve_glyph_name(cmap: Dict[int, str], glyph_set, char: str) -> str:
    glyph_name = cmap.get(ord(char))
    if glyph_name and glyph_name in glyph_set:
        return glyph_name
    if ".notdef" in glyph_set:
        return ".notdef"
    return next(iter(glyph_set.keys()))


def build_paths(
    text: str,
    font: TTFont,
    enable_kerning: bool,
) -> tuple[list[str], float, float, float]:
    glyph_set = font.getGlyphSet()
    h_metrics = font["hmtx"].metrics
    cmap = font.getBestCmap() or {}
    kerning_pairs = build_kerning_pairs(font) if enable_kerning else {}

    paths: list[str] = []
    x_cursor = 0.0
    min_x = math.inf
    max_x = -math.inf
    prev_glyph: str | None = None

    for char in text:
        glyph_name = resolve_glyph_name(cmap, glyph_set, char)

        if enable_kerning and prev_glyph:
            x_cursor += kerning_pairs.get((prev_glyph, glyph_name), 0)

        glyph = glyph_set[glyph_name]

        svg_pen = SVGPathPen(glyph_set)
        transform_pen = TransformPen(svg_pen, (1, 0, 0, 1, x_cursor, 0))
        glyph.draw(transform_pen)
        path_data = svg_pen.getCommands()
        if path_data:
            paths.append(f'<path d="{path_data}" fill="currentColor"/>')

        bounds_pen = BoundsPen(glyph_set)
        bounds_transform = TransformPen(bounds_pen, (1, 0, 0, 1, x_cursor, 0))
        glyph.draw(bounds_transform)
        if bounds_pen.bounds:
            glyph_min_x, _, glyph_max_x, _ = bounds_pen.bounds
            min_x = min(min_x, glyph_min_x)
            max_x = max(max_x, glyph_max_x)

        advance_width = h_metrics.get(glyph_name, (0, 0))[0]
        x_cursor += advance_width
        prev_glyph = glyph_name

    if math.isinf(min_x):
        min_x = 0.0
    if math.isinf(max_x):
        max_x = x_cursor

    max_x = max(max_x, x_cursor)
    return paths, min_x, max_x, x_cursor


def render_svg(text: str, font: TTFont, enable_kerning: bool) -> str:
    paths, min_x, max_x, advance = build_paths(text, font, enable_kerning)
    ascent = font["hhea"].ascent
    descent = font["hhea"].descent
    height = max(ascent - descent, 1.0)
    width = max(max_x - min_x, advance, 1.0)
    x_shift = -min(0.0, min_x)

    view_box = f"0 0 {width:.2f} {height:.2f}"
    transform = f"translate({x_shift:.2f}, {ascent:.2f}) scale(1,-1)"
    if paths:
        paths_markup = "\n    ".join(paths)
    else:
        paths_markup = ""

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" role="img">\n'
        f'  <g transform="{transform}">\n'
        f"    {paths_markup}\n"
        "  </g>\n"
        "</svg>\n"
    )


def main() -> None:
    args = parse_args()
    font_path = Path(args.font_file).expanduser()
    out_path = Path(args.out_file)

    if not font_path.exists():
        msg = f"Font file not found: {font_path}"
        raise FileNotFoundError(msg)

    collection, font = load_font(font_path, args.ttf_index)
    try:
        svg_content = render_svg(args.text, font, args.kerning)
    finally:
        collection.close()

    out_path.write_text(svg_content, encoding="utf-8")


if __name__ == "__main__":
    main()
