import cadgb


def test_units_and_scale_headers():
    dwg = cadgb.new_document(100)
    header = dwg.doc.header
    assert header["$INSUNITS"] == 4        # millimetres
    assert header["$DIMSCALE"] == 100
    assert header["$LTSCALE"] == 100
    assert header["$MEASUREMENT"] == 1


def test_dimstyles_created_with_factors():
    dwg = cadgb.new_document(100)
    assert dwg.doc.dimstyles.get("DIM").dxf.dimlfac == 1.0
    assert dwg.doc.dimstyles.get("DIM-EV").dxf.dimlfac == 0.5
    dim = dwg.doc.dimstyles.get("DIM").dxf
    assert dim.dimscale == 100
    assert dim.dimdec == 0
    assert dim.dimzin == 8
    assert dim.dimtad == 1


def test_text_style_uses_ttf_font():
    dwg = cadgb.new_document(100)
    font = dwg.doc.styles.get("Standard").dxf.font
    assert font
    assert not font.lower().endswith(".shx")


def test_guess_font_prefers_existing_file():
    font = cadgb.guess_font()
    assert isinstance(font, str) and font
