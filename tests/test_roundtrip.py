import ezdxf

import cadgb


def _build():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    sheet.frame(
        "A3",
        project="测试项目",
        drawing_name="测试图纸",
        scale_text="1:100",
        drawing_no="水-01",
        designer="张三",
    )
    sheet.rect(0, 0, 8000, 5000, layer=cadgb.L_POOL)
    sheet.line(0, 4000, 8000, 4000, layer=cadgb.L_WATER)
    sheet.hdim((0, 0), (8000, 0), base=(4000, -1200))
    sheet.vdim((0, 0), (0, 5000), base=(-1200, 2500))
    sheet.elev(8000, 5000, "+0.20")
    sheet.north(14000, 14000)
    return dwg


def test_save_and_reload(tmp_path):
    dwg = _build()
    path = tmp_path / "drawing.dxf"
    dwg.save(path)
    assert path.exists()

    reloaded = ezdxf.readfile(str(path))
    before = dwg.inspect()
    after = cadgb.inspect_doc(reloaded)
    assert after["entities"] == before["entities"]
    assert after["dimensions"] == 2
    assert after["dim_blocks"] == 2
    assert after["insunits"] == 4


def test_lint_is_clean_for_a_well_built_sheet():
    dwg = _build()
    assert cadgb.lint(dwg.doc) == []


def test_lint_flags_missing_dimensions():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    sheet.rect(0, 0, 6000, 4000)
    sheet.txt("6000", 3000, -500)
    warnings = cadgb.lint(dwg.doc)
    assert any("DIMENSION" in warning for warning in warnings)


def test_lint_flags_shx_font_with_chinese_text():
    dwg = cadgb.new_document(100)
    dwg.doc.styles.get("Standard").dxf.font = "txt.shx"
    sheet = dwg.sheet()
    sheet.txt("中文说明文字", 0, 0)
    for _ in range(12):
        sheet.line(0, 0, 1000, 0)
    warnings = cadgb.lint(dwg.doc)
    assert any("CJK" in warning for warning in warnings)


def test_inspect_dxf_reads_file(tmp_path):
    dwg = _build()
    path = tmp_path / "x.dxf"
    dwg.save(path)
    info = cadgb.inspect_dxf(path)
    assert info["dimensions"] == 2
    assert cadgb.L_POOL in info["layers"]
