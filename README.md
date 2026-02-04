# toy-font-outliner

Render the outlines of any string from a TrueType Collection (.ttc) file and export them as a standalone SVG. The script uses [fonttools](https://github.com/fonttools/fonttools) to read glyph data and optional kerning.

## Requirements

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) for dependency management

## Setup

```bash
uv sync
```

`uv` creates `.venv` and installs the required dependency (`fonttools`).

## Usage

```bash
uv run python main.py \
  -f "/System/Library/Fonts/Avenir Next.ttc" \
  -i 0 \
  -t "FONT" \
  -o font.svg \
  -k
```

Arguments:

- `-f / --font-file` – Path to the input `.ttc` file (required)
- `-i / --ttf-index` – Index of the `.ttf` inside the collection (required)
- `-t / --text` – Text string to outline (required)
- `-o / --out-file` – Output SVG path, defaults to `output.svg`
- `-k / --kerning` – Enable kerning pairs when positioning glyphs

The resulting SVG uses `currentColor`, so you can recolor it from CSS or the embedding document. The baseline of the font becomes the horizontal origin, and the geometry is normalized into the `viewBox`.

## Development Notes

- Format code with `ruff format main.py`
- Run the script through `uv run python main.py ...`
