"""Layer palette for Chinese engineering drawings.

Colours are AutoCAD Colour Index (ACI) numbers; lineweights are in 1/100 mm,
matching the values conventions most Chinese drawing offices expect.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

__all__ = [
    "LayerSpec",
    "DEFAULT_LAYERS",
    "LAYER_TABLE",
    "add_layers",
    "L_FRAME",
    "L_POOL",
    "L_BUILDING",
    "L_EQUIPMENT",
    "L_ROAD",
    "L_GREEN",
    "L_PIPE",
    "L_WATER",
    "L_DIM",
    "L_TEXT",
    "L_AXIS",
    "L_SYMBOL",
    "L_FILL",
    "L_SECTION",
]

L_FRAME = "图框"
L_POOL = "池体"
L_BUILDING = "建筑物"
L_EQUIPMENT = "设备"
L_ROAD = "道路"
L_GREEN = "绿化"
L_PIPE = "管线"
L_WATER = "水面"
L_DIM = "标注"
L_TEXT = "文字"
L_AXIS = "轴线"
L_SYMBOL = "符号"
L_FILL = "填充"
L_SECTION = "剖面"


@dataclass(frozen=True)
class LayerSpec:
    """One layer definition."""

    name: str
    color: int
    description: str = ""
    linetype: str = "CONTINUOUS"
    lineweight: int = 18  # 1/100 mm


DEFAULT_LAYERS: tuple = (
    LayerSpec(L_FRAME, 7, "图框与标题栏", lineweight=50),
    LayerSpec(L_POOL, 4, "构筑物池壁/轮廓", lineweight=50),
    LayerSpec(L_BUILDING, 2, "房屋建筑", lineweight=35),
    LayerSpec(L_EQUIPMENT, 6, "设备、管件、栏杆", lineweight=25),
    LayerSpec(L_ROAD, 8, "道路及场地", lineweight=25),
    LayerSpec(L_GREEN, 3, "绿化", lineweight=18),
    LayerSpec(L_PIPE, 5, "工艺管线", linetype="DASHED", lineweight=30),
    LayerSpec(L_WATER, 5, "水面线", linetype="DASHED", lineweight=25),
    LayerSpec(L_DIM, 1, "尺寸标注", lineweight=18),
    LayerSpec(L_TEXT, 7, "文字说明", lineweight=18),
    LayerSpec(L_AXIS, 1, "中心线/轴线", linetype="CENTER", lineweight=18),
    LayerSpec(L_SYMBOL, 7, "指北针/图例/剖切符号", lineweight=18),
    LayerSpec(L_FILL, 8, "图案填充", lineweight=13),
    LayerSpec(L_SECTION, 6, "剖面线", lineweight=30),
)

LAYER_TABLE = {spec.name: spec for spec in DEFAULT_LAYERS}


def add_layers(doc, specs: Sequence[LayerSpec] = DEFAULT_LAYERS) -> None:
    """Create ``specs`` in ``doc``; existing layers are left untouched."""

    existing = {layer.dxf.name for layer in doc.layers}
    available_linetypes = {lt.dxf.name for lt in doc.linetypes}
    for spec in specs:
        if spec.name in existing:
            continue
        linetype = spec.linetype if spec.linetype in available_linetypes else "CONTINUOUS"
        layer = doc.layers.add(name=spec.name, color=spec.color, linetype=linetype)
        layer.dxf.lineweight = spec.lineweight
        if spec.description:
            layer.description = spec.description
