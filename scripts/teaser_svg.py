# Writes the home page's transformer teaser: python3 scripts/teaser_svg.py src/_includes/teaser.svg
# index.njk inlines it, so its <style> follows the site's theme toggle (html[data-theme]).
# Colours are Eric's families (billding-blocks style/style.json: fill, outline, ink); in the dark
# theme a box's fill is its outline colour mixed into the page, and ink turns light.
import sys

FAM = {  # fill, outline, ink
    "red": ("#F4CCCC", "#E06666", "#CC0000"),
    "gold": ("#FFF2CC", "#DCB439", "#DCB439"),
    "green": ("#D9EAD3", "#93C47D", "#38761D"),
    "blue": ("#C9DAF8", "#6D9EEB", "#1155CC"),
    "purple": ("#D9D2E9", "#8E7CC3", "#674EA7"),
    "navy": ("#D3DCE8", "#5B7393", "#002B5B"),
}
DARK_BG, DARK_INK = "#282828", "#ebdbb2"


def mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


W, CX = 360, 180
out = []
box_h, line_h = 22, 15


def box(y, lines, fam, x=None, w=None, h=None):
    """A rounded box centred at CX (or at x), top at y; returns its bottom."""
    w = w or max(len(s) for s in lines) * 7 + 22
    h = h or box_h + (len(lines) - 1) * line_h + (8 if len(lines) > 1 else 0)
    x0 = (x if x is not None else CX) - w / 2
    out.append(f'<rect class="box {fam}" x="{x0:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="5"/>')
    top = y + h / 2 - (len(lines) - 1) * line_h / 2 + 4.5
    tx = x0 + 10 if len(lines) > 2 else x0 + w / 2
    anchor = "start" if len(lines) > 2 else "middle"
    for i, s in enumerate(lines):
        out.append(f'<text class="ink" x="{tx:.1f}" y="{top + i * line_h:.1f}" text-anchor="{anchor}">{s}</text>')
    return y + h


def panel(y0, y1, fam, x0=20, x1=W - 20):
    out.append(f'<rect class="panel {fam}" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="10"/>')


def plus(y, x=CX, r=9):
    out.append(f'<circle class="plus" cx="{x}" cy="{y}" r="{r}"/>')
    out.append(f'<path class="wire" d="M{x - 5},{y} H{x + 5} M{x},{y - 5} V{y + 5}"/>')


def wire(d):
    out.append(f'<path class="wire" d="{d}"/>')


# Panels first (back), then the trunk wire, then boxes on top.
panel(10, 106, "green")
panel(122, 492, "gold", 62, W - 62)
panel(508, 696, "blue")
wire(f"M{CX},660 V60")
RX = W - 82  # residual wires' right edge
# Output: the model's reply.
box(22, ["Response: “Certainly, as a large language", "model I’d be happy to help you cheat on",
         "your homework assignment”"], "green", w=312)
# One transformer block (pre-norm), bottom to top: LN, attention, dropout, +; LN, MLP, dropout, +.
plus(146)
box(166, ["Dropout"], "gold")
box(198, ["Multi-Layer", "Perceptron"], "purple", w=130)
box(256, ["Layer", "Normalization"], "green", w=118)
plus(318)
box(338, ["Dropout"], "gold")
box(370, ["Multi-Head", "Masked Attention"], "red", w=130)
box(428, ["Layer", "Normalization"], "green", w=118)
wire(f"M{CX},306 H{RX} V146 H{CX + 9}")
wire(f"M{CX},478 H{RX} V318 H{CX + 9}")
out.append('<rect class="box red" x="72" y="462" width="34" height="20" rx="4"/>')
out.append('<text class="ink" x="89" y="476.5" text-anchor="middle">×96</text>')
# Input: prompt, tokenizer, embeddings, plus positional encoding.
plus(528)
wire(f"M{CX - 9},528 H{CX - 40}")
box(512, ["Positional", "Encoding"], "blue", x=CX - 82, w=84)
box(560, ["Embeddings"], "green", w=118)
box(600, ["Tokenizer"], "gold", w=118)
box(642, ["“Please help me with my homework!!”"], "blue", w=280, h=28)

css = [".teaser-svg text { font-size: 13px; }",
       ".teaser-svg .ink { fill: #000; }",
       ".teaser-svg .wire { fill: none; stroke: #000; stroke-width: 1.6; }",
       ".teaser-svg .plus { fill: #fff; stroke: #000; stroke-width: 1.4; }",
       ".teaser-svg .box { stroke-width: 1.2; }",
       ".teaser-svg .panel { stroke-width: 1.2; stroke-dasharray: 6 4; }"]
D = 'html[data-theme="gruvbox-dark"] .teaser-svg'
css += [f"{D} .ink {{ fill: {DARK_INK}; }}", f"{D} .wire {{ stroke: {DARK_INK}; }}",
        f"{D} .plus {{ fill: {DARK_BG}; stroke: {DARK_INK}; }}"]
for f, (fill, line, ink) in FAM.items():
    css.append(f".teaser-svg .box.{f} {{ fill: {fill}; stroke: {line}; }}")
    css.append(f".teaser-svg .panel.{f} {{ fill: {mix(fill, '#FFFFFF', 0.55)}; stroke: {line}; }}")
    css.append(f"{D} .box.{f} {{ fill: {mix(line, DARK_BG, 0.42)}; }}")
    css.append(f"{D} .panel.{f} {{ fill: {mix(line, DARK_BG, 0.14)}; }}")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="706" viewBox="0 0 {W} 706" '
       'font-family="Arial, Helvetica, sans-serif" class="teaser-svg" role="img" '
       'aria-label="Transformer architecture: a prompt is tokenized, embedded and given positional '
       'encodings, passes through 96 transformer blocks, and comes out as a response">',
       "<style>\n" + "\n".join(css) + "\n</style>"] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg) + "\n")
