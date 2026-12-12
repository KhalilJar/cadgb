"""Mixed-axis scales: horizontal 1:100, vertical exaggerated with DIM-EV.

The distance between two levels is measured in model units, but an elevation
drawing is usually drawn with a 2x vertical exaggeration, so vertical
dimensions must be multiplied by 0.5 (that is what the ``DIM-EV`` style does).

    python examples/mixed_scale_elevation.py
"""

from __future__ import annotations

from pathlib import Path

import cadgb


def main() -> int:
    out_dir = Path("examples/out")
    out_dir.mkdir(parents=True, exist_ok=True)

    scale = 100          # horizontal 1:100
    exaggeration = 2.0   # vertical stretched x2

    dwg = cadgb.new_document(scale=scale)
    sheet = dwg.sheet()
    sheet.frame(
        "A2",
        project="某污水处理站",
        drawing_name="工艺高程图",
        scale_text="横 1:100  竖 1:50",
        drawing_no="水-02",
        designer="—",
        date="2026-12",
    )

    # process levels (drawing Y = real elevation * exaggeration)
    levels = [("集水池", 0.00), ("调节池", 1.20), ("气浮", 1.70), ("A/O 池", 1.90)]
    x = 8000.0
    step = 12000.0
    floor = 0.0
    for name, level in levels:
        top = floor + level * exaggeration * 1000
        sheet.rect(x, floor, 8000, 4000, layer=cadgb.L_POOL, lw=50)
        sheet.pline(
            [(x, floor + 200 + level * exaggeration * 1000), (x + 8000, floor + 200 + level * exaggeration * 1000)],
            layer=cadgb.L_WATER,
        )
        sheet.txt(name, x + 4000, floor + 2000, 3.0)
        sheet.elev(x + 8000, floor + level * exaggeration * 1000, f"{level:+.2f}", side="r")
        sheet.arrow(x + 8000, floor + 2200, x + step, floor + 2200, size=3.5)
        x += step

    # vertical dimensions use the elevation style (factor 0.5)
    sheet.vdim((8000, 0), (8000, 4000), base=(6500, 2000), style="DIM-EV")
    sheet.hdim((8000, 0), (16000, 0), base=(12000, -1500))

    sheet.txt("竖向尺寸按 1:50 反算（DIM-EV 样式 dimlfac=0.5）", 20000, -3000, 3.0)

    dxf = sheet.save(out_dir / "mixed_scale_elevation.dxf")
    print(f"wrote {dxf}")
    for warning in cadgb.lint(dwg.doc):
        print(f"  lint: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
