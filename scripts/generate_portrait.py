from __future__ import annotations

import argparse
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
GRID_COLUMNS = 68
GRID_ROWS = 51
FONT_SIZE = 16
FONT_ADVANCE = 12
LINE_HEIGHT = 16
CLEAR_BOX = (0, 0, 850, 825)
PORTRAIT_ORIGIN = (17, 0)
FRAME_COUNT = 57


def subject_mask(size: tuple[int, int]) -> Image.Image:
    width, height = size
    # Suppress the dark backdrop while preserving the photographed silhouette.
    outline = (
        (0.27, 0.06),
        (0.37, 0.035),
        (0.51, 0.045),
        (0.62, 0.08),
        (0.68, 0.15),
        (0.72, 0.24),
        (0.735, 0.33),
        (0.73, 0.41),
        (0.70, 0.49),
        (0.67, 0.55),
        (0.64, 0.60),
        (0.71, 0.63),
        (0.79, 0.66),
        (0.87, 0.71),
        (0.94, 0.77),
        (0.98, 0.85),
        (1.0, 0.91),
        (1.0, 1.0),
        (0.0, 1.0),
        (0.0, 0.91),
        (0.03, 0.85),
        (0.08, 0.78),
        (0.15, 0.72),
        (0.23, 0.67),
        (0.30, 0.63),
        (0.33, 0.60),
        (0.29, 0.55),
        (0.25, 0.48),
        (0.22, 0.40),
        (0.215, 0.32),
        (0.23, 0.24),
        (0.25, 0.16),
    )
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(
        [(round(x * width), round(y * height)) for x, y in outline],
        fill=255,
    )
    return mask


def load_braille_font() -> ImageFont.FreeTypeFont:
    windows = Path(os.environ.get("WINDIR", r"C:\Windows"))
    candidates = (
        windows / "Fonts" / "seguisym.ttf",
        windows / "Fonts" / "arial.ttf",
    )
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), FONT_SIZE)
    raise FileNotFoundError("A Windows font with Braille glyphs is required.")


def braille_rows(source: Image.Image) -> list[str]:
    width = GRID_COLUMNS * FONT_ADVANCE
    height = GRID_ROWS * LINE_HEIGHT
    image = ImageOps.fit(
        source.convert("RGB"),
        (width, height),
        method=Image.Resampling.LANCZOS,
    ).convert("L")
    mask = subject_mask((width, height))
    image = Image.composite(image, Image.new("L", (width, height), 255), mask)
    image = ImageOps.autocontrast(image, cutoff=(1, 1))
    image = ImageOps.equalize(image)
    image = ImageEnhance.Contrast(image).enhance(1.25)
    image = image.filter(ImageFilter.UnsharpMask(radius=2, percent=160, threshold=3))
    image = image.point(
        [round(255 * (value / 255) ** 0.72) for value in range(256)]
    )

    pixel = image.load()
    samples = Image.new("L", (GRID_COLUMNS * 2, GRID_ROWS * 4))
    sampled = samples.load()
    for row in range(GRID_ROWS):
        for column in range(GRID_COLUMNS):
            left = column * FONT_ADVANCE
            top = row * LINE_HEIGHT
            for dot_row in range(4):
                for dot_column in range(2):
                    x = left + (3 if dot_column == 0 else 9)
                    y = top + (2 + dot_row * 4)
                    sampled[column * 2 + dot_column, row * 4 + dot_row] = pixel[x, y]

    dots = samples.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
    dot_pixel = dots.load()
    rows = []
    for row in range(GRID_ROWS):
        characters = []
        for column in range(GRID_COLUMNS):
            mask = 0
            for dot_row, dot_column, bit in (
                (0, 0, 0),
                (1, 0, 1),
                (2, 0, 2),
                (0, 1, 3),
                (1, 1, 4),
                (2, 1, 5),
                (3, 0, 6),
                (3, 1, 7),
            ):
                if dot_pixel[column * 2 + dot_column, row * 4 + dot_row] == 0:
                    mask |= 1 << bit
            characters.append(chr(0x2800 + mask))
        rows.append("".join(characters))
    return rows


def render_portrait(rows: list[str]) -> Image.Image:
    width = GRID_COLUMNS * FONT_ADVANCE
    height = GRID_ROWS * LINE_HEIGHT
    mask = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    font = load_braille_font()
    glyph_top = font.getbbox("\u28ff")[1]
    if font.getlength("\u28ff") != FONT_ADVANCE:
        raise ValueError("The installed Braille font does not match the expected cell width.")
    for row, text in enumerate(rows):
        draw.text((0, row * LINE_HEIGHT - glyph_top), text, font=font, fill=255)
    mask = mask.point(lambda value: 255 if value >= 128 else 0)
    return mask


def compose(
    template_path: Path,
    mask: Image.Image,
    dot_color: tuple[int, int, int],
) -> Image.Image:
    with Image.open(template_path) as image:
        image.seek(image.n_frames - 1)
        canvas = image.convert("RGB")
    background = canvas.getpixel((0, 0))
    ImageDraw.Draw(canvas).rectangle(CLEAR_BOX, fill=background)
    canvas.paste(dot_color, PORTRAIT_ORIGIN, mask)
    return canvas


def save_animation(image: Image.Image, destination: Path) -> None:
    frames = []
    durations = []
    width, height = image.size
    for frame_index in range(FRAME_COUNT):
        frame = image.copy()
        if frame_index < FRAME_COUNT - 1:
            reveal_height = round(height * (frame_index + 1) / (FRAME_COUNT - 1))
            draw = ImageDraw.Draw(frame)
            draw.rectangle((0, reveal_height, width, height), fill=image.getpixel((0, 0)))
            durations.append(70)
        else:
            durations.append(7000)
        frames.append(frame)
    destination.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        destination,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=1,
        disposal=2,
        optimize=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate light and dark Braille portrait GIFs.")
    parser.add_argument("--source", required=True, type=Path, help="Original portrait photograph.")
    parser.add_argument("--assets", type=Path, default=ROOT / "assets", help="Assets directory.")
    parser.add_argument("--preview-dir", type=Path, help="Optional directory for static preview PNGs.")
    arguments = parser.parse_args()

    with Image.open(arguments.source) as source:
        rows = braille_rows(source)

    theme = "light"
    dot_color = (0, 0, 0)
    mask = render_portrait(rows)
    output = compose(arguments.assets / f"identity-{theme}.gif", mask, dot_color)
    if arguments.preview_dir:
        arguments.preview_dir.mkdir(parents=True, exist_ok=True)
        output.save(arguments.preview_dir / f"identity-{theme}-preview.png")
    save_animation(output, arguments.assets / f"identity-{theme}.gif")


if __name__ == "__main__":
    main()
