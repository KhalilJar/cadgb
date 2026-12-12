import cadgb


def _frame_rects(dwg):
    sizes = []
    for entity in dwg.msp.query("LWPOLYLINE"):
        if entity.dxf.layer != cadgb.L_FRAME:
            continue
        points = list(entity.get_points("xy"))
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        sizes.append((round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2)))
    return sizes


def test_a2_frame_and_binding_margin():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    layout = sheet.frame("A2")

    assert layout["paper"] == (594.0, 420.0)
    sizes = _frame_rects(dwg)
    assert (59400.0, 42000.0) in sizes          # trimmed sheet
    assert (55900.0, 40000.0) in sizes          # 25 mm binding + 10 mm others


def test_title_block_position_and_size():
    dwg = cadgb.new_document(100)
    layout = dwg.sheet().frame("A2")
    assert layout["w"] == 18000.0
    assert layout["h"] == 4000.0
    assert layout["x"] == 40400.0       # 59400 - 1000 - 18000
    assert layout["y"] == 1000.0


def test_title_fields_written():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    sheet.frame(
        "A2",
        project="某污水处理站",
        drawing_name="总平面布置图",
        scale_text="1:100",
        drawing_no="水-01",
        designer="张三",
        date="2026-12",
    )
    texts = [entity.dxf.text for entity in dwg.msp.query("TEXT")]
    for expected in ("某污水处理站", "总平面布置图", "1:100", "水-01", "张三", "2026-12"):
        assert expected in texts


def test_all_paper_sizes_supported():
    for kind, (w, h) in cadgb.PAPER_SIZES.items():
        dwg = cadgb.new_document(50)
        layout = dwg.sheet().frame(kind)
        assert layout["paper"] == (w, h)
        assert (w * 50, h * 50) in _frame_rects(dwg)


def test_unknown_paper_size_raises():
    dwg = cadgb.new_document(100)
    try:
        dwg.sheet().frame("B5")
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("expected ValueError for unsupported paper size")


def test_unknown_title_field_raises():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    layout = sheet.frame("A2")
    try:
        sheet.title(layout, nonexistent="x")
    except TypeError:
        pass
    else:  # pragma: no cover
        raise AssertionError("expected TypeError for unknown title field")
