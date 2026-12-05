"""Generates placeholder PNGs and docs/ART_GUIDE.md.

Existing PNGs are never overwritten, so your drawings are safe.
Requires: pip install pillow
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "frontend/public/art"

# name, width, height, stretch slice (px, or None), what to draw
ASSETS = {
    "Brand and backgrounds": [
        ("logo", 640, 160, None, "Wide logo: a price tag with a flipping arrow on the left, the words 'Thrift Flip Ledger' hand-lettered to the right. Transparent background."),
        ("favicon", 128, 128, None, "Just the price tag from the logo, thick outline, readable when tiny."),
        ("background", 512, 512, None, "Seamless repeating tile, very pale (kraft paper, faint gingham or ledger lines). Left edge must match right, top must match bottom."),
        ("login-hero", 800, 500, None, "Scene of a thrift rack, a box of finds and a coin jar. Transparent or soft background."),
    ],
    "Stretchable frames": [
        ("panel", 192, 192, 48, "Card behind forms, items and stats: a sheet of paper with a hand-drawn border and a light, plain center."),
        ("button", 240, 96, 32, "Main button: a filled, rounded tag shape in a strong but LIGHT color (text on it is dark). No words."),
        ("button-pressed", 240, 96, 32, "Same button, slightly darker and shifted down, as if pushed."),
        ("button-secondary", 240, 96, 32, "Quieter button: white or pale fill with an outline."),
        ("input", 240, 96, 32, "Text box: white center, thin sketchy outline."),
        ("input-focus", 240, 96, 32, "Same text box with a thicker, colored outline."),
    ],
    "Small controls": [
        ("select-arrow", 48, 48, None, "Downward chevron or little arrow."),
        ("nav-inventory", 64, 64, None, "Cardboard box."),
        ("nav-dashboard", 64, 64, None, "Three rising bars."),
        ("nav-logout", 64, 64, None, "Door with an arrow pointing out."),
        ("bar-fill", 64, 48, None, "Texture for profit chart bars: green crayon or hatching. Repeats left to right."),
        ("bar-loss", 64, 48, None, "Texture for loss bars: red hatching, in a different direction from bar-fill so color is not the only cue."),
    ],
    "Category icons": [
        ("cat-clothing", 128, 128, None, "T-shirt on a hanger."),
        ("cat-shoes", 128, 128, None, "One sneaker, side view."),
        ("cat-electronics", 128, 128, None, "Retro handheld game or camera."),
        ("cat-home", 128, 128, None, "Table lamp."),
        ("cat-books", 128, 128, None, "Stack of three books."),
        ("cat-other", 128, 128, None, "Mystery box with a question mark."),
    ],
    "Status badges": [
        ("status-bought", 192, 72, None, "Blue sticker with the word BOUGHT."),
        ("status-listed", 192, 72, None, "Yellow sticker with the word LISTED."),
        ("status-sold", 192, 72, None, "Green rubber stamp with the word SOLD."),
        ("status-returned", 192, 72, None, "Red sticker with the word RETURNED and a U-turn arrow."),
    ],
    "Empty states": [
        ("photo-placeholder", 400, 400, None, "A camera or blank polaroid, shown when an item has no photo."),
        ("empty-inventory", 480, 360, None, "An open, empty cardboard box with a moth or tumbleweed."),
        ("empty-dashboard", 480, 360, None, "A blank ledger book with a pencil."),
    ],
}

guide = [
    "# Art guide",
    "",
    "Save each drawing as a PNG in `frontend/public/art/`, using the exact file name, over the placeholder.",
    "Refresh the browser to see it. Sizes are in pixels (2x display size, so drawings stay sharp).",
    "",
    "- Use transparency outside the shape, except for `background`.",
    "- Draw no words except in the logo and status badges. All other text is added by the app.",
    "- Use dark text-friendly (light) centers on frames.",
    "- **Stretchable frames:** the app slices them into nine parts. Keep corners inside the corner",
    "  squares of the stated size. Edges and center get stretched, so keep them plain or evenly textured.",
    "- Suggested order: panel, button, input, logo, category icons, then the rest.",
]
ART.mkdir(parents=True, exist_ok=True)
for section, rows in ASSETS.items():
    guide += ["", f"## {section}", "", "| File | Size | Corner size | What to draw |", "|---|---|---|---|"]
    for name, w, h, cut, text in rows:
        guide.append(f"| `{name}.png` | {w}×{h} | {cut or '-'} | {text} |")
        path = ART / f"{name}.png"
        if path.exists():
            continue
        fill = {"background": "#f6f2ea", "bar-fill": "#4a9d6a", "bar-loss": "#d26a5c",
                "button": "#ffd36b", "button-pressed": "#eab945"}.get(name, "#ffffff" if cut else "#e4ded2")
        img = Image.new("RGBA", (w, h), fill)
        d = ImageDraw.Draw(img)
        if name not in ("background", "bar-fill", "bar-loss"):
            d.rectangle([1, 1, w - 2, h - 2], outline="#2563eb" if name == "input-focus" else "#8a8273", width=4)
        if not cut and w >= 128 and name != "background":
            label = name.removeprefix("cat-").removeprefix("status-")
            d.text((w / 2, h / 2), label, fill="#333333", anchor="mm", font_size=max(18, min(w, h) // 7))
        img.save(path)
(ROOT / "docs/ART_GUIDE.md").write_text("\n".join(guide) + "\n", encoding="utf-8")
