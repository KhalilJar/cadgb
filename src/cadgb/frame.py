"""Sheet frame and GB/T 10609.1-style title block."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from .layers import L_FRAME

__all__ = ["PAPER_SIZES", "Margins", "TitleBlock", "draw_frame", "fill_title"]

#: Trimmed sheet sizes in millimetres (landscape).
PAPER_SIZES: Dict[str, Tuple[float, float]] = {
    "A0": (1189.0, 841.0),
    "A1": (841.0, 594.0),
    "A2": (594.0, 420.0),
    "A3": (420.0, 297.0),
    "A4": (297.0, 210.0),
}


@dataclass(frozen=True)
class Margins:
    """Inner frame offsets from the trimmed sheet edge."""

    binding: float = 25.0  # 装订边
    other: float = 10.0    # 其余三边


@dataclass(frozen=True)
class TitleBlock:
    """Title block geometry, default 180 x 40 mm at the lower-right corner."""

    width: float = 180.0
    height: float = 40.0
    name_split: float = 130.0   # vertical divider: left fields | right fields
    row_split: float = 65.0     # vertical divider inside the lower-left row
    rows: Tuple[float, ...] = (0.0, 8.0, 16.0, 28.0)


DEFAULT_TITLE_BLOCK = TitleBlock()

TITLE_FIELDS = (
    "project",
    "drawing_name",
    "scale_text",
    "drawing_no",
    "designer",
    "drafter",
    "checker",
    "approver",
    "date",
    "unit_text",
)


def draw_frame(
    sheet,
    kind: str = "A2",
    *,
    margins: Optional[Margins] = None,
    title_block: Optional[TitleBlock] = None,
    fields: Optional[Dict[str, str]] = None,
) -> dict:
    """Draw the sheet border and title block; return the layout geometry.

    The returned dict has ``x``, ``y``, ``w``, ``h``, ``xr`` (title block, in
    model units) and ``paper`` (``(width, height)`` of the trimmed sheet).
    """

    s = sheet.s
    if kind not in PAPER_SIZES:
        raise ValueError(
            f"unknown paper size {kind!r}; choose from {sorted(PAPER_SIZES)}"
        )
    margins = margins or Margins()
    tb = title_block or DEFAULT_TITLE_BLOCK

    W, H = (v * s for v in PAPER_SIZES[kind])
    ox, oy = sheet.ox, sheet.oy

    # trimmed sheet + inner frame
    sheet.rect(ox, oy, W, H, layer=L_FRAME, lw=70)
    left = ox + margins.binding * s
    bottom = oy + margins.other * s
    sheet.rect(
        left,
        bottom,
        W - (margins.binding + margins.other) * s,
        H - 2 * margins.other * s,
        layer=L_FRAME,
        lw=50,
    )

    # title block
    tbw, tbh = tb.width * s, tb.height * s
    x0 = ox + W - margins.other * s - tbw
    y0 = oy + margins.other * s
    sheet.rect(x0, y0, tbw, tbh, layer=L_FRAME, lw=50)
    xr = x0 + tb.name_split * s

    row_list = sorted(tb.rows)
    for y_off in row_list:
        sheet.line(x0, y0 + y_off * s, x0 + tbw, y0 + y_off * s, layer=L_FRAME, lw=35)
    sheet.line(xr, y0, xr, y0 + tbh, layer=L_FRAME, lw=35)
    if len(row_list) >= 2:
        first_top = row_list[1]
        sheet.line(
            x0 + tb.row_split * s, y0, x0 + tb.row_split * s, y0 + first_top * s,
            layer=L_FRAME, lw=35,
        )

    # left-side labels
    row_h = (row_list[1] - row_list[0]) if len(row_list) >= 2 else 8.0
    sheet.txt("设 计", x0 + 12 * s, y0 + 4 * s, 2.2, L_FRAME)
    sheet.txt("制 图", x0 + 78 * s, y0 + 4 * s, 2.2, L_FRAME)
    sheet.txt("校 核", x0 + 12 * s, y0 + (4 + row_h) * s, 2.2, L_FRAME)
    sheet.txt("审 核", x0 + 78 * s, y0 + (4 + row_h) * s, 2.2, L_FRAME)
    sheet.txt("工程名称", x0 + 12 * s, y0 + 22 * s, 2.2, L_FRAME)
    sheet.txt("图    名", x0 + 12 * s, y0 + 34 * s, 2.2, L_FRAME)
    # right-side labels
    sheet.txt("单位: mm", xr + 12 * s, y0 + 34 * s, 2.0, L_FRAME)
    sheet.txt("比 例", xr + 12 * s, y0 + 22 * s, 2.2, L_FRAME)
    sheet.txt("图 号", xr + 12 * s, y0 + 12 * s, 2.2, L_FRAME)
    sheet.txt("日 期", xr + 12 * s, y0 + 4 * s, 2.2, L_FRAME)

    layout = {
        "x": x0,
        "y": y0,
        "w": tbw,
        "h": tbh,
        "xr": xr,
        "paper": (PAPER_SIZES[kind][0], PAPER_SIZES[kind][1]),
        "kind": kind,
        "inner": (left, bottom, W - (margins.binding + margins.other) * s, H - 2 * margins.other * s),
    }

    if fields:
        fill_title(sheet, layout, **fields)
    return layout


def fill_title(sheet, layout: dict, **fields: str) -> dict:
    """Write title block values. Unknown keywords raise ``TypeError``."""

    unknown = set(fields) - set(TITLE_FIELDS)
    if unknown:
        raise TypeError(f"unknown title field(s): {', '.join(sorted(unknown))}")

    s = sheet.s
    x0, y0, xr = layout["x"], layout["y"], layout["xr"]
    values = {name: fields.get(name, "") for name in TITLE_FIELDS}

    sheet.txt(values["project"], x0 + 70 * s, y0 + 22 * s, 3.2, L_FRAME)
    sheet.txt(values["drawing_name"], x0 + 70 * s, y0 + 33 * s, 5.5, L_FRAME)

    sheet.txt(values["designer"] or "—", x0 + 42 * s, y0 + 4 * s, 2.8, L_FRAME)
    sheet.txt(values["drafter"] or "—", x0 + 108 * s, y0 + 4 * s, 2.8, L_FRAME)
    sheet.txt(values["checker"] or "—", x0 + 42 * s, y0 + 12 * s, 2.8, L_FRAME)
    sheet.txt(values["approver"] or "—", x0 + 108 * s, y0 + 12 * s, 2.8, L_FRAME)

    sheet.txt(values["scale_text"], xr + 33 * s, y0 + 22 * s, 2.8, L_FRAME)
    sheet.txt(values["drawing_no"], xr + 33 * s, y0 + 12 * s, 3.0, L_FRAME)
    sheet.txt(values["date"], xr + 31 * s, y0 + 4 * s, 2.6, L_FRAME)
    if values["unit_text"]:
        sheet.txt(values["unit_text"], xr + 33 * s, y0 + 34 * s, 2.2, L_FRAME)
    return values
