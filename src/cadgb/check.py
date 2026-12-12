"""Introspection and linting: catch the mistakes that silently ruin a drawing."""

from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List

import ezdxf

__all__ = ["inspect_doc", "inspect_dxf", "lint"]

_CJK = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")
_SHX_LIKE = re.compile(r"\.shx$", re.IGNORECASE)
_NO_CJK_FONTS = {"txt", "simplex", "romans", "romand", "romant", "monotxt", "complex", "gothic", "gbenor", "gbeitc"}


def inspect_doc(doc) -> Dict[str, object]:
    """Return a summary of a DXF document (entities, dimensions, layers, units)."""

    msp = doc.modelspace()
    by_type = Counter(entity.dxftype() for entity in msp)
    dim_blocks = [block.name for block in doc.blocks if block.name.startswith("*D")]
    return {
        "entities": sum(by_type.values()),
        "by_type": dict(by_type),
        "dimensions": by_type.get("DIMENSION", 0),
        "dim_blocks": len(dim_blocks),
        "dim_styles": sorted({e.dxf.dimstyle for e in msp if e.dxftype() == "DIMENSION"}),
        "layers": [layer.dxf.name for layer in doc.layers],
        "text_styles": {style.dxf.name: style.dxf.get("font", "") for style in doc.styles},
        "insunits": doc.header.get("$INSUNITS"),
        "ltscale": doc.header.get("$LTSCALE"),
        "dimscale": doc.header.get("$DIMSCALE"),
    }


def inspect_dxf(path) -> Dict[str, object]:
    return inspect_doc(ezdxf.readfile(str(path)))


def lint(doc, *, min_entities: int = 10) -> List[str]:
    """Return human-readable warnings about a drawing.

    The checks mirror the failure modes that are invisible in a preview:
    fake dimensions, unreadable CJK text, one-colour layers.
    """

    warnings: List[str] = []
    info = inspect_doc(doc)
    msp = doc.modelspace()
    texts = list(msp.query("TEXT MTEXT"))

    if info["entities"] < min_entities:
        warnings.append(
            f"only {info['entities']} entities in modelspace (need at least {min_entities})"
        )

    if info["dimensions"] == 0:
        numeric = [
            t.dxf.text for t in texts
            if re.fullmatch(r"\d{3,6}", (t.dxf.text if t.dxftype() == "TEXT" else t.text).strip())
        ]
        hint = f"; {len(numeric)} numeric texts look like hand-drawn dimensions" if numeric else ""
        warnings.append(f"no DIMENSION entities — dimensions are probably lines+text{hint}")

    colors = {layer.dxf.color for layer in doc.layers if layer.dxf.name not in ("0", "Defpoints")}
    if len(colors) <= 1:
        warnings.append("every layer uses the same colour; a differentiated palette reads better")

    styles = {style.dxf.name: (style.dxf.get("font", "") or "") for style in doc.styles}
    used_styles = set()
    for entity in msp.query("TEXT MTEXT"):
        used_styles.add(entity.dxf.get("style", "Standard"))
    for name in sorted(used_styles):
        font = styles.get(name, "")
        bare = font.rsplit(".", 1)[0].lower() if font else ""
        is_shx = bool(_SHX_LIKE.search(font)) or bare in _NO_CJK_FONTS
        if is_shx and any(_CJK.search(_text_of(t)) for t in texts if t.dxf.get("style", "Standard") == name):
            warnings.append(
                f"text style {name!r} uses font {font!r}, which has no CJK glyphs — "
                "Chinese text will show as '?' in AutoCAD"
            )

    for entity in texts:
        text = _text_of(entity)
        if "??" in text or text.strip().startswith("?"):
            warnings.append(f"text contains '?' characters: {text!r} ({entity.dxftype()})")
            break

    return warnings


def _text_of(entity) -> str:
    return entity.dxf.text if entity.dxftype() == "TEXT" else entity.text
