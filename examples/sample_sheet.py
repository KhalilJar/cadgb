"""Minimal example: an A3 sheet with frame, pool, dimensions, symbols.

    python examples/sample_sheet.py            # write DXF
    python examples/sample_sheet.py --png      # write DXF + PNG preview
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cadgb


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--png", action="store_true", help="also render a PNG preview")
    parser.add_argument("--out-dir", default="examples/out")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    scale = 50
    dwg = cadgb.new_document(scale=scale)
    sheet = dwg.sheet()
    sheet.frame(
        "A3",
        project="某污水处理站",
        drawing_name="调节池平面图",
        scale_text="1:50",
        drawing_no="水-01",
        designer="—",
        date="2026-12",
    )

    x0, y0, w, h = 5000.0, 5000.0, 8000.0, 5000.0
    sheet.rect(x0, y0, w, h, layer=cadgb.L_POOL, lw=50)
    sheet.rect(x0 + 250, y0 + 250, w - 500, h - 500, layer=cadgb.L_POOL, lw=35)
    sheet.line(x0 + 250, y0 + h - 800, x0 + w - 250, y0 + h - 800, layer=cadgb.L_WATER)

    sheet.hdim((x0, y0), (x0 + w, y0), base=(x0 + w / 2, y0 - 1500))
    sheet.vdim((x0, y0), (x0, y0 + h), base=(x0 - 1500, y0 + h / 2))
    sheet.txt("调节池  8.0x5.0  H=3.5", x0 + w / 2, y0 + h / 2, 3.0)
    sheet.elev(x0 + w - 250, y0 + h - 800, "+1.20")
    sheet.north(x0 + w + 2000, y0 + h - 1500)
    sheet.legend(1200, 12500,
                 [("pool", "构筑物"), ("water", "水面线"), ("pipe", "工艺管线")],
                 width=46.0)

    dxf = sheet.save(out_dir / "sample_sheet.dxf")
    print(f"wrote {dxf}")
    for warning in cadgb.lint(dwg.doc):
        print(f"  lint: {warning}")

    if args.png:
        png = cadgb.render_png(dxf, out_dir / "sample_sheet.png", paper="A3", scale=scale)
        print(f"wrote {png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
