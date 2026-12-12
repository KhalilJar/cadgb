"""Document creation: units, text style, layers and scale-aware dimension styles."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, Iterable, Optional, Sequence

import ezdxf

from .layers import DEFAULT_LAYERS, LayerSpec, add_layers

__all__ = [
    "DEFAULT_FONT",
    "FONT_CANDIDATES",
    "DEFAULT_DIMSTYLES",
    "Drawing",
    "new_document",
    "find_font",
    "guess_font",
    "create_dimstyle",
]

DEFAULT_FONT = "simhei.ttf"

#: Tried in order when the requested font cannot be located on this machine.
FONT_CANDIDATES = (
    "simhei.ttf",          # Windows 黑体
    "msyh.ttc",            # Windows 微软雅黑
    "simsun.ttc",          # Windows 宋体
    "NotoSansCJK-Regular.ttc",      # Linux / Noto
    "NotoSansSC-Regular.otf",
    "SourceHanSansSC-Regular.otf",  # macOS / Adobe
    "DejaVuSans.ttf",
)

_FONT_DIRS = (
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
    r"C:\Windows\Fonts",
    "/System/Library/Fonts",
    "/Library/Fonts",
    "/usr/share/fonts",
    "/usr/local/share/fonts",
    os.path.expanduser("~/.fonts"),
    os.path.expanduser("~/Library/Fonts"),
)

#: Dimension style name -> measurement factor. ``DIM-EV`` is for vertical
#: dimensions on an elevation drawing that is exaggerated in Y.
DEFAULT_DIMSTYLES: Dict[str, float] = {"DIM": 1.0, "DIM-EV": 0.5}


def _iter_font_files(directory: str, max_depth: int = 2):
    base_depth = directory.rstrip("/\\").count(os.sep)
    for root, dirs, files in os.walk(directory):
        if root.count(os.sep) - base_depth >= max_depth:
            dirs[:] = []
        for name in files:
            yield os.path.join(root, name)


def find_font(preferred: Optional[str] = None) -> Optional[str]:
    """Return the basename of the first font found locally, else ``None``.

    Only the *file name* is stored in the DXF; AutoCAD resolves it on the
    machine that opens the drawing, so this is a best-effort sanity check.
    """

    names = []
    if preferred:
        names.append(preferred)
    names.extend(n for n in FONT_CANDIDATES if n != preferred)

    for name in names:
        if os.path.isabs(name) and os.path.exists(name):
            return os.path.basename(name)
        for directory in _FONT_DIRS:
            candidate = os.path.join(directory, name)
            if os.path.exists(candidate):
                return name
        for directory in _FONT_DIRS:
            if not os.path.isdir(directory):
                continue
            try:
                for path in _iter_font_files(directory):
                    if os.path.basename(path).lower() == name.lower():
                        return name
            except OSError:  # pragma: no cover - unreadable font dir
                continue
    return None


def guess_font(preferred: Optional[str] = None) -> str:
    """Like :func:`find_font` but always returns a usable file name."""

    return find_font(preferred) or preferred or DEFAULT_FONT


def create_dimstyle(doc, name: str, scale: float, factor: float = 1.0) -> None:
    """Create (or replace) a dimension style tuned for ``scale``."""

    if name in doc.dimstyles:
        del doc.dimstyles[name]
    d = doc.dimstyles.add(name).dxf
    d.dimscale = float(scale)
    d.dimtxt = 2.5
    d.dimasz = 2.5
    d.dimexo = 2.0
    d.dimexe = 3.0
    d.dimgap = 0.8
    d.dimtad = 1        # text above dimension line
    d.dimtih = 0        # text aligned with dimension line
    d.dimtoh = 0
    d.dimlfac = float(factor)
    d.dimdec = 0        # integers only
    d.dimzin = 8        # suppress trailing zeros
    d.dimtxsty = "Standard"
    d.dimclrd = 1
    d.dimclre = 1
    d.dimclrt = 1
    d.dimlwd = 18
    d.dimlwe = 18
    d.dimse1 = 0
    d.dimse2 = 0
    d.dimtmove = 0


@dataclass
class Drawing:
    """A DXF document plus the sheet settings used to build it."""

    doc: ezdxf.document.Drawing
    scale: float
    font: str

    @property
    def msp(self):
        return self.doc.modelspace()

    def sheet(self, ox: float = 0.0, oy: float = 0.0):
        """Return a :class:`cadgb.Sheet` bound to this drawing."""

        from .sheet import Sheet

        return Sheet(self, ox=ox, oy=oy)

    def save(self, path) -> str:
        self.doc.saveas(str(path))
        return str(path)

    # convenient alias
    to_dxf = save

    def inspect(self) -> dict:
        from .check import inspect_doc

        return inspect_doc(self.doc)


def new_document(
    scale: float = 100,
    *,
    font: Optional[str] = None,
    layers: Sequence[LayerSpec] = DEFAULT_LAYERS,
    dimstyles: Optional[Dict[str, float]] = None,
    dxfversion: str = "R2010",
    setup: bool = True,
) -> Drawing:
    """Create a drawing pre-configured for a ``1:scale`` sheet.

    Units are millimetres, ``$LTSCALE``/``$DIMSCALE`` follow ``scale`` and one
    dimension style is created per entry of ``dimstyles`` (default ``DIM`` and
    ``DIM-EV``).
    """

    font_name = guess_font(font)
    doc = ezdxf.new(dxfversion, setup=setup)
    doc.header["$INSUNITS"] = 4     # millimetres
    doc.header["$LUNITS"] = 2
    doc.header["$LUPREC"] = 0
    doc.header["$LTSCALE"] = float(scale)
    doc.header["$DIMSCALE"] = float(scale)
    doc.header["$TEXTSIZE"] = 3.5 * float(scale)
    doc.header["$MEASUREMENT"] = 1

    style = doc.styles.get("Standard")
    style.dxf.font = font_name
    style.dxf.bigfont = ""
    style.dxf.width = 1.0

    add_layers(doc, layers)

    for name, factor in (dimstyles if dimstyles is not None else DEFAULT_DIMSTYLES).items():
        create_dimstyle(doc, name, scale, factor)

    return Drawing(doc=doc, scale=float(scale), font=font_name)
