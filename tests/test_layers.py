import cadgb


def test_default_layer_names_unique():
    names = [spec.name for spec in cadgb.DEFAULT_LAYERS]
    assert len(names) == len(set(names))


def test_default_palette_has_several_colours():
    colours = {spec.color for spec in cadgb.DEFAULT_LAYERS}
    assert len(colours) >= 4
    assert 4 in colours and 1 in colours


def test_add_layers_is_idempotent():
    dwg = cadgb.new_document(100)
    cadgb.add_layers(dwg.doc)
    names = [layer.dxf.name for layer in dwg.doc.layers]
    assert names.count(cadgb.L_POOL) == 1


def test_lineweights_and_linetypes_applied():
    dwg = cadgb.new_document(100)
    pool = dwg.doc.layers.get(cadgb.L_POOL)
    pipe = dwg.doc.layers.get(cadgb.L_PIPE)
    assert pool.dxf.lineweight == 50
    assert pipe.dxf.linetype == "DASHED"


def test_custom_layer_spec():
    dwg = cadgb.new_document(100, layers=[cadgb.LayerSpec("自定义", 3, "custom")])
    assert "自定义" in [layer.dxf.name for layer in dwg.doc.layers]
