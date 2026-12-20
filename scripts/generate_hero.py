#!/usr/bin/env python3
"""Generate monochrome light- and dark-mode LED portrait banners."""

from html import escape
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps


ROOT = Path(__file__).resolve().parents[1]
GRID_COLUMNS = 42
GRID_ROWS = 46
PORTRAIT_CELL = 6
PORTRAIT_GAP = 2
WIDTH = 1200
HEIGHT = 420

LIGHT_PALETTE = ("#000000", "#0d1117", "#1a1a1a", "#2b2b2b", "#4a4a4a", "#6e6e6e")
DARK_PALETTE = (
    "#111111",
    "#1a1a1a",
    "#2b2b2b",
    "#4a4a4a",
    "#6e6e6e",
    "#929292",
    "#bdbdbd",
    "#e6e6e6",
)

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
}


def find_portrait() -> Path:
    candidates = (
        ROOT / "portrait.jpg",
        ROOT / "portrait.png",
        ROOT / "assets" / "portrait.jpg",
        ROOT / "assets" / "portrait.png",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        "Portrait not found. Add portrait.jpg or portrait.png in the repository "
        "root or assets/."
    )


def portrait_luminance(path: Path) -> list[list[int]]:
    image = Image.open(path).convert("RGB")
    image = ImageOps.fit(
        image,
        (GRID_COLUMNS, GRID_ROWS),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5),
    ).convert("L")
    image = ImageOps.autocontrast(image, cutoff=1)
    image = ImageEnhance.Contrast(image).enhance(1.35)
    pixels = list(image.tobytes())
    return [pixels[row * GRID_COLUMNS : (row + 1) * GRID_COLUMNS] for row in range(GRID_ROWS)]


def rounded_pixel(x: float, y: float, size: float, color: str, radius: float) -> str:
    return (
        f'<rect x="{x:.2f}" y="{y:.2f}" width="{size:.2f}" height="{size:.2f}" '
        f'rx="{radius:.2f}" fill="{color}"/>'
    )


def palette_color(value: int, palette: tuple[str, ...]) -> str:
    return palette[min(len(palette) - 1, value * len(palette) // 256)]


def portrait_pixels(
    luminance: list[list[int]], x: float, y: float, palette: tuple[str, ...]
) -> str:
    pixels = []
    stride = PORTRAIT_CELL + PORTRAIT_GAP
    for row, values in enumerate(luminance):
        for column, value in enumerate(values):
            pixels.append(
                rounded_pixel(
                    x + column * stride,
                    y + row * stride,
                    PORTRAIT_CELL,
                    palette_color(value, palette),
                    1.5,
                )
            )
    return "\n".join(pixels)


def word_pixels(x: float, y: float, color: str) -> str:
    cell = 12
    gap = 3
    advance = cell + gap
    character_gap = advance
    pixels = []
    for letter_index, letter in enumerate("ABDALLAH"):
        pattern = FONT[letter]
        letter_x = x + letter_index * (5 * advance + character_gap)
        for row, line in enumerate(pattern):
            for column, lit in enumerate(line):
                if lit == "1":
                    pixels.append(
                        rounded_pixel(
                            letter_x + column * advance,
                            y + row * advance,
                            cell,
                            color,
                            2,
                        )
                    )
    return "\n".join(pixels)


def svg_document(dark: bool, luminance: list[list[int]]) -> str:
    if dark:
        background = "#050505"
        text = "#e6e6e6"
        muted = "#929292"
        divider = "#2b2b2b"
        portrait_palette = DARK_PALETTE
        word_color = "#e6e6e6"
    else:
        background = "#fafafa"
        text = "#0d1117"
        muted = "#4a4a4a"
        divider = "#d0d0d0"
        portrait_palette = LIGHT_PALETTE
        word_color = "#000000"

    portrait = portrait_pixels(luminance, 48, 27, portrait_palette)
    word = word_pixels(430, 42, word_color)
    tagline = escape("Data Scientist building ML systems, CV pipelines & RL-powered infra")
    location = escape("Giza, Egypt")
    marker = "\n".join(
        rounded_pixel(430 + column * 7, 250 + row * 7, 5, muted, 1)
        for row, line in enumerate(("111", "101", "111"))
        for column, lit in enumerate(line)
        if lit == "1"
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="title description">
  <title id="title">Abdallah — Data Scientist</title>
  <desc id="description">A monochrome LED dot-matrix portrait beside the pixel display name ABDALLAH, a data science tagline, and Giza, Egypt.</desc>
  <rect width="{WIDTH}" height="{HEIGHT}" fill="{background}"/>
  <g shape-rendering="geometricPrecision">
    {portrait}
    {word}
  </g>
  <path d="M430 171H1148" stroke="{divider}" stroke-width="1"/>
  <text x="430" y="215" fill="{text}" font-family="Arial, Helvetica, sans-serif" font-size="20" letter-spacing="0.15">
    {tagline}
  </text>
  <g>{marker}</g>
  <text x="463" y="270" fill="{muted}" font-family="Arial, Helvetica, sans-serif" font-size="17" letter-spacing="0.6">
    {location}
  </text>
</svg>
"""


def main() -> None:
    luminance = portrait_luminance(find_portrait())
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    light_banner = svg_document(False, luminance)
    (assets / "hero-banner.svg").write_text(light_banner, encoding="utf-8")
    (assets / "hero-light.svg").write_text(light_banner, encoding="utf-8")
    (assets / "hero-dark.svg").write_text(svg_document(True, luminance), encoding="utf-8")


if __name__ == "__main__":
    main()
