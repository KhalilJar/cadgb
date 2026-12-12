import cadgb


def test_elevation_mark_geometry():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    sheet.elev(10000, 20000, "+0.20")

    triangles = [
        entity for entity in dwg.msp.query("LWPOLYLINE")
        if list(entity.get_points("xy")) and len(list(entity.get_points("xy"))) == 3
    ]
    assert len(triangles) == 1
    points = list(triangles[0].get_points("xy"))
    assert points[0] == (10000.0, 20000.0)

    texts = [entity.dxf.text for entity in dwg.msp.query("TEXT")]
    assert "+0.20" in texts


def test_elevation_flip_and_side():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    sheet.elev(0, 0, "-1.00", side="l", flip=True)
    triangles = [
        entity for entity in dwg.msp.query("LWPOLYLINE")
        if len(list(entity.get_points("xy"))) == 3
    ]
    points = list(triangles[0].get_points("xy"))
    assert all(p[1] >= 0 for p in points)   # triangle above the level line


def test_north_arrow():
    dwg = cadgb.new_document(100)
    dwg.sheet().north(5000, 5000)
    assert len(list(dwg.msp.query("CIRCLE"))) == 1
    texts = [entity.dxf.text for entity in dwg.msp.query("TEXT")]
    assert "N" in texts


def test_legend_rows():
    dwg = cadgb.new_document(50)
    dwg.sheet().legend(0, 0, [("pool", "构筑物"), ("pipe", "管线")], width=40.0)
    texts = [entity.dxf.text for entity in dwg.msp.query("TEXT")]
    assert "图 例" in texts
    assert "构筑物" in texts and "管线" in texts


def test_legend_rejects_unknown_kind():
    dwg = cadgb.new_document(50)
    try:
        dwg.sheet().legend(0, 0, [("nope", "x")])
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("expected ValueError for unknown legend kind")


def test_arrow_draws_head():
    dwg = cadgb.new_document(100)
    dwg.sheet().arrow(0, 0, 5000, 0)
    assert len(list(dwg.msp.query("LINE"))) == 1
    assert len(list(dwg.msp.query("HATCH"))) == 1
