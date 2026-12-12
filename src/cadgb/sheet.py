"""The :class:`Sheet` facade: primitives, text, real dimensions and symbols."""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict, Iterable, Optional, Sequence, Tuple

from ezdxf.enums import TextEntityAlignment

from . import frame as _frame
from . import symbols as _symbols
from .layers import (
    L_DIM,
    L_FILL,
    L_POOL,
    L_SECTION,
    L_SYMBOL,
    L_TEXT,
)

if TYPE_CHECKING:  # pragma: no cover
    from .document import Drawing

__all__ = ["Sheet", "ALIGN"]

ALIGN: Dict[str, TextEntityAlignment] = {
    "mc": TextEntityAlignment.MIDDLE_CENTER,
    "ml": TextEntityAlignment.MIDDLE_LEFT,
    "mr": TextEntityAlignment.MIDDLE_RIGHT,
    "bl": TextEntityAlignment.BOTTOM_LEFT,
    "bc": TextEntityAlignment.BOTTOM_CENTER,
    "br": TextEntityAlignment.BOTTOM_RIGHT,
    "tl": TextEntityAlignment.TOP_LEFT,
    "tc": TextEntityAlignment.TOP_CENTER,
    "tr": TextEntityAlignment.TOP_RIGHT,
}


class Sheet:
    """Drawing helper bound to one drawing and one plot scale."""

    def __init__(self, drawing: "Drawing", ox: float = 0.0, oy: float = 0.0):
        self.drawing = drawing
        self.doc = drawing.doc
        self.msp = drawing.doc.modelspace()
        self.s = float(drawing.scale)
        self.ox = float(ox)
        self.oy = float(oy)

    # ------------------------------------------------------------------ primitives
    def line(self, x1, y1, x2, y2, layer: str = L_TEXT, lw: Optional[int] = None):
        attribs = {"layer": layer}
        if lw:
            attribs["lineweight"] = lw
        return self.msp.add_line((x1, y1), (x2, y2), dxfattribs=attribs)

    def pline(self, points: Sequence[Tuple[float, float]], layer: str = L_TEXT,
              close: bool = False, lw: Optional[int] = None):
        attribs = {"layer": layer}
        if lw:
            attribs["lineweight"] = lw
        return self.msp.add_lwpolyline(points, close=close, dxfattribs=attribs)

    def rect(self, x, y, w, h, layer: str = L_POOL, lw: Optional[int] = None):
        return self.pline(
            [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], layer=layer, close=True, lw=lw
        )

    def circle(self, cx, cy, r, layer: str = L_SYMBOL):
        return self.msp.add_circle((cx, cy), r, dxfattribs={"layer": layer})

    def solid_hatch(self, points, color: int = 254, layer: str = L_FILL,
                    alpha: Optional[int] = None):
        hatch = self.msp.add_hatch(dxfattribs={"layer": layer})
        hatch.set_solid_fill(color=color)
        if alpha is not None:
            hatch.transparency = alpha
        hatch.paths.add_polyline_path(points, is_closed=True)
        return hatch

    def pattern_hatch(self, points, pattern: str = "ANSI31", scale: float = 1.0,
                      color: int = 8, layer: str = L_FILL, angle: float = 0.0):
        hatch = self.msp.add_hatch(dxfattribs={"layer": layer, "color": color})
        hatch.set_pattern_fill(pattern, scale=scale * self.s, angle=angle)
        hatch.paths.add_polyline_path(points, is_closed=True)
        return hatch

    # ------------------------------------------------------------------------ text
    def txt(self, text: str, x: float, y: float, h: float = 2.5, layer: str = L_TEXT,
            align: str = "mc", rot: float = 0.0, style: str = "Standard"):
        """Place a single-line text; ``h`` is the plotted height in mm."""

        entity = self.msp.add_text(
            text, height=h * self.s, rotation=rot,
            dxfattribs={"layer": layer, "style": style},
        )
        entity.set_placement((x, y), align=ALIGN[align])
        return entity

    text = txt

    def mtext(self, text: str, x: float, y: float, h: float = 2.5, layer: str = L_TEXT,
              width: Optional[float] = None, align: str = "mc", style: str = "Standard"):
        attribs = {"layer": layer, "style": style, "char_height": h * self.s,
                   "attachment_point": 5 if align == "mc" else 1}
        entity = self.msp.add_mtext(text, dxfattribs=attribs)
        if width:
            entity.dxf.width = width
        entity.set_location((x, y))
        return entity

    # ------------------------------------------------------------------ dimensions
    def hdim(self, p1, p2, base: Optional[Tuple[float, float]] = None, style: str = "DIM",
             text: str = "<>", factor: Optional[float] = None, layer: str = L_DIM):
        """Horizontal linear dimension (a real DIMENSION entity)."""

        base = base or ((p1[0] + p2[0]) / 2, min(p1[1], p2[1]) - 800 * self.s)
        override = {"dimlfac": factor} if factor is not None else None
        dim = self.msp.add_linear_dim(
            base=base, p1=p1, p2=p2, angle=0, dimstyle=style, text=text,
            override=override, dxfattribs={"layer": layer},
        )
        dim.render()
        return dim

    def vdim(self, p1, p2, base: Optional[Tuple[float, float]] = None, style: str = "DIM",
             text: str = "<>", factor: Optional[float] = None, layer: str = L_DIM):
        """Vertical linear dimension (a real DIMENSION entity)."""

        base = base or (min(p1[0], p2[0]) - 800 * self.s, (p1[1] + p2[1]) / 2)
        override = {"dimlfac": factor} if factor is not None else None
        dim = self.msp.add_linear_dim(
            base=base, p1=p1, p2=p2, angle=90, dimstyle=style, text=text,
            override=override, dxfattribs={"layer": layer},
        )
        dim.render()
        return dim

    def rdim(self, center, radius: float, base, style: str = "DIM", text: str = "<>",
             layer: str = L_DIM):
        """Radial dimension."""

        dim = self.msp.add_radius_dim(
            center=center, radius=radius, location=base, dimstyle=style, text=text,
            dxfattribs={"layer": layer},
        )
        dim.render()
        return dim

    # --------------------------------------------------------------------- symbols
    def elev(self, x: float, y: float, value: str, **kwargs):
        """Elevation mark, see :func:`cadgb.symbols.elevation`."""

        return _symbols.elevation(self, x, y, value, **kwargs)

    def arrow(self, x1: float, y1: float, x2: float, y2: float, **kwargs):
        """Flow arrow, see :func:`cadgb.symbols.arrow`."""

        return _symbols.arrow(self, x1, y1, x2, y2, **kwargs)

    def north(self, cx: float, cy: float, **kwargs):
        return _symbols.north(self, cx, cy, **kwargs)

    def legend(self, x: float, y: float, rows: Iterable[tuple], **kwargs):
        return _symbols.legend(self, x, y, rows, **kwargs)

    # ----------------------------------------------------------------------- sheet
    def frame(self, kind: str = "A2", **fields) -> dict:
        """Draw the border/title block; any ``TITLE_FIELDS`` given are filled in."""

        return _frame.draw_frame(self, kind, fields=fields or None)

    def title(self, layout: dict, **fields) -> dict:
        return _frame.fill_title(self, layout, **fields)

    def save(self, path) -> str:
        return self.drawing.save(path)
