# Art guide

Save each drawing as a PNG in `frontend/public/art/`, using the exact file name, over the placeholder.
Refresh the browser to see it. Sizes are in pixels (2x display size, so drawings stay sharp).

- Use transparency outside the shape, except for `background`.
- Draw no words except in the logo and status badges. All other text is added by the app.
- Use dark text-friendly (light) centers on frames.
- **Stretchable frames:** the app slices them into nine parts. Keep corners inside the corner
  squares of the stated size. Edges and center get stretched, so keep them plain or evenly textured.
- Suggested order: panel, button, input, logo, category icons, then the rest.

## Brand and backgrounds

| File | Size | Corner size | What to draw |
|---|---|---|---|
| `logo.png` | 640×160 | - | Wide logo: a price tag with a flipping arrow on the left, the words 'Thrift Flip Ledger' hand-lettered to the right. Transparent background. |
| `favicon.png` | 128×128 | - | Just the price tag from the logo, thick outline, readable when tiny. |
| `background.png` | 512×512 | - | Seamless repeating tile, very pale (kraft paper, faint gingham or ledger lines). Left edge must match right, top must match bottom. |
| `login-hero.png` | 800×500 | - | Scene of a thrift rack, a box of finds and a coin jar. Transparent or soft background. |

## Stretchable frames

| File | Size | Corner size | What to draw |
|---|---|---|---|
| `panel.png` | 192×192 | 48 | Card behind forms, items and stats: a sheet of paper with a hand-drawn border and a light, plain center. |
| `button.png` | 240×96 | 32 | Main button: a filled, rounded tag shape in a strong but LIGHT color (text on it is dark). No words. |
| `button-pressed.png` | 240×96 | 32 | Same button, slightly darker and shifted down, as if pushed. |
| `button-secondary.png` | 240×96 | 32 | Quieter button: white or pale fill with an outline. |
| `input.png` | 240×96 | 32 | Text box: white center, thin sketchy outline. |
| `input-focus.png` | 240×96 | 32 | Same text box with a thicker, colored outline. |

## Small controls

| File | Size | Corner size | What to draw |
|---|---|---|---|
| `select-arrow.png` | 48×48 | - | Downward chevron or little arrow. |
| `nav-inventory.png` | 64×64 | - | Cardboard box. |
| `nav-dashboard.png` | 64×64 | - | Three rising bars. |
| `nav-logout.png` | 64×64 | - | Door with an arrow pointing out. |
| `bar-fill.png` | 64×48 | - | Texture for profit chart bars: green crayon or hatching. Repeats left to right. |
| `bar-loss.png` | 64×48 | - | Texture for loss bars: red hatching, in a different direction from bar-fill so color is not the only cue. |

## Category icons

| File | Size | Corner size | What to draw |
|---|---|---|---|
| `cat-clothing.png` | 128×128 | - | T-shirt on a hanger. |
| `cat-shoes.png` | 128×128 | - | One sneaker, side view. |
| `cat-electronics.png` | 128×128 | - | Retro handheld game or camera. |
| `cat-home.png` | 128×128 | - | Table lamp. |
| `cat-books.png` | 128×128 | - | Stack of three books. |
| `cat-other.png` | 128×128 | - | Mystery box with a question mark. |

## Status badges

| File | Size | Corner size | What to draw |
|---|---|---|---|
| `status-bought.png` | 192×72 | - | Blue sticker with the word BOUGHT. |
| `status-listed.png` | 192×72 | - | Yellow sticker with the word LISTED. |
| `status-sold.png` | 192×72 | - | Green rubber stamp with the word SOLD. |
| `status-returned.png` | 192×72 | - | Red sticker with the word RETURNED and a U-turn arrow. |

## Empty states

| File | Size | Corner size | What to draw |
|---|---|---|---|
| `photo-placeholder.png` | 400×400 | - | A camera or blank polaroid, shown when an item has no photo. |
| `empty-inventory.png` | 480×360 | - | An open, empty cardboard box with a moth or tumbleweed. |
| `empty-dashboard.png` | 480×360 | - | A blank ledger book with a pencil. |
