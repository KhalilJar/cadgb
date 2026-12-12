"""cadgb — Chinese GB-style engineering drawing templates for ezdxf.

The library does not draw for you; it encodes the *conventions* that make a
drawing look like a real Chinese engineering drawing: a layer palette with
colours and lineweights, an A0–A4 sheet frame with binding margin, a
GB/T 10609.1 style title block, real DIMENSION entities, elevation marks,
north arrow and legend.

Quick start::

    import cadgb

    dwg = cadgb.new_document(scale=100)          # 1:100
    sh = dwg.sheet()
    sh.frame("A2", project="某污水处理站", drawing_name="总平面布置图",
             scale_text="1:100", drawing_no="水-01", designer="张三")
    sh.rect(0, 0, 12000, 8000, layer=cadgb.L_POOL)
    sh.hdim((0, 0), (12000, 0), base=(0, -1500))
    sh.save("plan.dxf")
"""

from __future__ import annotations

from .check import inspect_doc, inspect_dxf, lint
from .document import (
    DEFAULT_FONT,
    FONT_CANDIDATES,
    Drawing,
    find_font,
    guess_font,
    new_document,
)
from .frame import PAPER_SIZES, Margins, TitleBlock, draw_frame, fill_title
from .layers import (
    DEFAULT_LAYERS,
    L_AXIS,
    L_BUILDING,
    L_DIM,
    L_EQUIPMENT,
    L_FILL,
    L_FRAME,
    L_GREEN,
    L_PIPE,
    L_POOL,
    L_ROAD,
    L_SECTION,
    L_SYMBOL,
    L_TEXT,
    L_WATER,
    LayerSpec,
    add_layers,
)
from .render import render_png
from .sheet import Sheet
from .symbols import arrow, elevation, legend, north

__version__ = "0.1.0"

__all__ = [
    "__version__",
    # document
    "new_document", "Drawing", "DEFAULT_FONT", "FONT_CANDIDATES",
    "find_font", "guess_font",
    # layers
    "LayerSpec", "DEFAULT_LAYERS", "add_layers",
    "L_FRAME", "L_POOL", "L_BUILDING", "L_EQUIPMENT", "L_ROAD", "L_GREEN",
    "L_PIPE", "L_WATER", "L_DIM", "L_TEXT", "L_AXIS", "L_SYMBOL", "L_FILL",
    "L_SECTION",
    # sheet
    "Sheet", "PAPER_SIZES", "Margins", "TitleBlock", "draw_frame", "fill_title",
    # symbols
    "elevation", "arrow", "north", "legend",
    # output / checks
    "render_png", "inspect_doc", "inspect_dxf", "lint",
]
