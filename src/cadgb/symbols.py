"""Reusable drawing symbols: elevation mark, flow arrow, north arrow, legend."""

from __future__ import annotations

import math
from typing import Iterable, Sequence

from .layers import L_AXIS, L_BUILDING, L_DIM, L_GREEN, L_PIPE, L_POOL, L_ROAD, L_SYMBOL, L_WATER

__all__ = ["elevation", "arrow", "north", "legend", "LEGEND_KINDS"]

LEGEND_KINDS = ("pool", "building", "road", "green", "pipe", "water", "fence", "dimension")


def elevation(
    sheet,
    x: float,
    y: float,
    value: str,
    *,
    side: str = "r",
    flip: bool = False,
    height: float = 2.5,
    layer: str = L_DIM,
    text: str | None = None,
):
    """Draw an elevation mark (GB/T 50001) whose tip points at ``(x, y)``.

    ``side`` puts the value line to the right (``"r"``) or left (``"l"``);
    ``flip`` turns the triangle above the referenced level.
    """

    s = sheet.s
    direction = 1 if not flip else -1
    tri = [
        (x, y),
        (x - 1.5 * s, y - 3.0 * s * direction),
        (x + 1.5 * s, y - 3.0 * s * direction),
    ]
    sheet.pline(tri, layer=layer, close=True)

    if side == "l":
        x1, x2 = x - 1.5 * s, x - 12.0 * s
    else:
        x1, x2 = x + 1.5 * s, x + 12.0 * s
    sheet.line(x1, y, x2, y, layer=layer)

    tx = (x1 + x2) / 2
    ty = y + 0.4 * s if direction > 0 else y - 0.4 * s
    label = text if text is not None else value
    align = "bc" if direction > 0 else "tc"
    sheet.txt(label, tx, ty, height, layer, align)
    return tri


def arrow(
    sheet,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    layer: str = L_PIPE,
    size: float = 3.0,
    head: bool = True,
):
    """Flow arrow from ``(x1, y1)`` to ``(x2, y2)`` with a filled head."""

    sheet.line(x1, y1, x2, y2, layer=layer)
    if not head:
        return
    s = sheet.s
    angle = math.atan2(y2 - y1, x2 - x1)
    length = size * s
    half = 0.6 * length
    pts = [
        (x2, y2),
        (x2 - length * math.cos(angle) + half * math.sin(angle),
         y2 - length * math.sin(angle) - half * math.cos(angle)),
        (x2 - length * math.cos(angle) - half * math.sin(angle),
         y2 - length * math.sin(angle) + half * math.cos(angle)),
    ]
    hatch = sheet.msp.add_hatch(dxfattribs={"layer": layer})
    hatch.set_solid_fill(color=256)
    hatch.paths.add_polyline_path(pts, is_closed=True)


def north(
    sheet,
    cx: float,
    cy: float,
    *,
    r: float = 6.0,
    layer: str = L_SYMBOL,
    label: str = "N",
):
    """North arrow: circle plus a four-point arrow and a label."""

    s = sheet.s
    sheet.circle(cx, cy, r * s, layer=layer)
    pts = [
        (cx, cy + r * s),
        (cx - 0.9 * s, cy - 1.2 * s),
        (cx, cy - 0.5 * s),
        (cx + 0.9 * s, cy - 1.2 * s),
    ]
    sheet.pline(pts, layer=layer, close=True)
    hatch = sheet.msp.add_hatch(dxfattribs={"layer": layer})
    hatch.set_solid_fill(color=7)
    hatch.paths.add_polyline_path(pts, is_closed=True)
    sheet.txt(label, cx, cy + r * s + 2.5 * s, 3.0, layer, "bc")


def legend(
    sheet,
    x: float,
    y: float,
    rows: Iterable[tuple],
    *,
    title: str = "图 例",
    width: float = 44.0,
    row_height: float = 5.0,
    layer: str = L_SYMBOL,
):
    """Draw a legend box; ``rows`` is a sequence of ``(kind, label)`` pairs.

    Supported kinds are listed in :data:`LEGEND_KINDS`.
    """

    s = sheet.s
    rows = list(rows)
    height = row_height * (len(rows) + 1)
    sheet.rect(x, y, width * s, height * s, layer=layer)
    sheet.txt(title, x + width * s / 2, y + height * s - 3.0 * s, 3.0, layer)
    sheet.line(x, y + height * s - 5.5 * s, x + width * s, y + height * s - 5.5 * s, layer=layer)

    for index, (kind, label) in enumerate(rows):
        yy = y + height * s - (7.5 + index * row_height) * s
        cx = x + 5 * s
        if kind == "pool":
            sheet.rect(cx - 3 * s, yy - 2 * s, 6 * s, 4 * s, layer=L_POOL, lw=35)
            sheet.rect(cx - 2.2 * s, yy - 1.2 * s, 4.4 * s, 2.4 * s, layer=L_POOL, lw=18)
        elif kind == "building":
            sheet.rect(cx - 3 * s, yy - 2 * s, 6 * s, 4 * s, layer=L_BUILDING, lw=35)
        elif kind == "road":
            sheet.rect(cx - 3 * s, yy - 1.5 * s, 6 * s, 3 * s, layer=L_ROAD)
            sheet.solid_hatch(
                [
                    (cx - 3 * s, yy - 1.5 * s),
                    (cx + 3 * s, yy - 1.5 * s),
                    (cx + 3 * s, yy + 1.5 * s),
                    (cx - 3 * s, yy + 1.5 * s),
                ],
                color=253,
            )
        elif kind == "green":
            sheet.circle(cx, yy, 1.5 * s, layer=L_GREEN)
            sheet.line(cx, yy - 2.2 * s, cx, yy + 2.2 * s, layer=L_GREEN)
        elif kind == "pipe":
            sheet.line(cx - 3 * s, yy, cx + 3 * s, yy, layer=L_PIPE)
        elif kind == "water":
            sheet.line(cx - 3 * s, yy, cx + 3 * s, yy, layer=L_WATER)
        elif kind == "fence":
            sheet.line(cx - 3 * s, yy, cx + 3 * s, yy, layer=layer)
            for k in range(5):
                sheet.circle(cx - 3 * s + k * 1.5 * s, yy + 0.8 * s, 0.5 * s, layer=layer)
        elif kind == "dimension":
            sheet.line(cx - 3 * s, yy, cx + 3 * s, yy, layer=L_DIM)
            sheet.txt("6000", cx, yy + 1.5 * s, 1.8, L_DIM, "bc")
        else:
            raise ValueError(f"unknown legend kind {kind!r}; use one of {LEGEND_KINDS}")
        sheet.txt(label, x + 11 * s, yy, 2.5, layer, "ml")
