from pathlib import Path

import pytest

pytest.importorskip("matplotlib", reason="render extra not installed")

import cadgb  # noqa: E402


def _build(tmp_path):
    dwg = cadgb.new_document(50)
    sheet = dwg.sheet()
    sheet.frame("A4", project="render test", drawing_name="demo", scale_text="1:50")
    sheet.rect(1000, 1000, 6000, 3000, layer=cadgb.L_POOL)
    sheet.hdim((1000, 1000), (7000, 1000), base=(4000, 400))
    path = tmp_path / "sheet.dxf"
    dwg.save(path)
    return path


def test_render_png(tmp_path):
    dxf = _build(tmp_path)
    png = cadgb.render_png(dxf, None, paper="A4", scale=50, dpi=80)
    assert Path(png).stat().st_size > 1000


def test_render_monochrome(tmp_path):
    dxf = _build(tmp_path)
    png = cadgb.render_png(dxf, tmp_path / "mono.png", paper="A4", scale=50,
                           dpi=80, monochrome=True)
    assert Path(png).stat().st_size > 1000


def test_render_rejects_unknown_paper(tmp_path):
    dxf = _build(tmp_path)
    with pytest.raises(ValueError):
        cadgb.render_png(dxf, None, paper="B5")
