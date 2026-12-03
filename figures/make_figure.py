"""Render the documented coordinates as a PNG. Requires Inkscape on PATH."""

from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from verify import HEIGHT, MOVES, SOURCE_PIECES, TARGET_PIECES, point, move


NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
COLORS = ("#F3BE6D", "#A7D0D1", "#C1B0D5", "#AFCB91", "#E9A399", "#97BCD8")
LABELS = (point(".14", ".255"), point(".12", ".672"), point(".25", ".515"),
          point(".23", ".345"), point(".07", ".825"), point(".2", ".095"))
SCALE = 340


def element(parent, tag, **attributes):
    return ET.SubElement(parent, f"{{{NS}}}{tag}", {key.replace("_", "-"): str(value)
                                                    for key, value in attributes.items()})


def text(svg, x, y, label, size, anchor="start", weight="normal", color="#192e30"):
    element(svg, "text", x=x, y=y, fill=color, font_family="DejaVu Sans, sans-serif",
            text_anchor=anchor, font_size=size, font_weight=weight).text = label


def panel(svg, offset, baseline, pieces, labels):
    def screen(vertex):
        x, v = vertex
        return offset + SCALE * float(x), baseline - SCALE * float(v)

    for idx, (piece, label) in enumerate(zip(pieces, labels, strict=True)):
        points = " ".join(f"{x:.8f},{y:.8f}" for x, y in map(screen, piece))
        element(svg, "polygon", points=points, fill=COLORS[idx], stroke="#263d40",
                stroke_width=2.2, stroke_linejoin="round")
        x, y = screen(label)
        text(svg, x, y + 6.5, str(idx + 1), 19, "middle", "bold")


def main():
    svg = ET.Element(f"{{{NS}}}svg", width="1910", height="550", viewBox="0 0 1910 550")
    element(svg, "rect", width=1910, height=550, fill="#ffffff")
    text(svg, 68, 42, "Source triangle", 28, weight="bold")
    text(svg, 475, 42, "Reassembled triangle", 28, weight="bold")
    text(svg, 68, 77, f"Physical coordinates shown. Both diagrams enlarge vertical distances {int(1 / HEIGHT):,}×.",
         19, color="#4c6263")

    panel(svg, 68, 475, SOURCE_PIECES, LABELS)
    moved_labels = tuple(move((label,), motion)[0] for label, motion in zip(LABELS, MOVES, strict=True))
    panel(svg, 475, 135, TARGET_PIECES, moved_labels)

    text(svg, 68, 118, f"(0, {HEIGHT})", 17, "middle")
    text(svg, 68, 503, "(0, 0)", 17, "middle")
    text(svg, 408, 503, "(1, 0)", 17, "middle")
    text(svg, 475, 118, "(0, 0)", 17, "middle")
    text(svg, 1495, 503, f"(3, −{HEIGHT})", 17, "middle")
    text(svg, 1835, 503, f"(4, −{HEIGHT})", 17, "middle")

    output = HERE / "dissection.png"
    subprocess.run(["inkscape", "--pipe", "--export-type=png", "--export-width=2483",
                    f"--export-filename={output}"], input=ET.tostring(svg), check=True)


if __name__ == "__main__":
    main()

