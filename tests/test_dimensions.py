import cadgb


def _dimensions(dwg):
    return [entity for entity in dwg.msp if entity.dxftype() == "DIMENSION"]


def test_hdim_creates_real_dimension_entity():
    dwg = cadgb.new_document(1)
    dwg.sheet().hdim((0, 0), (6000, 0), base=(3000, -800))
    dims = _dimensions(dwg)
    assert len(dims) == 1
    assert dims[0].dxf.dimstyle == "DIM"
    assert dims[0].dxf.geometry.startswith("*D")
    assert dims[0].dxf.layer == cadgb.L_DIM


def test_vdim_uses_elevation_style():
    dwg = cadgb.new_document(50)
    dwg.sheet().vdim((0, 0), (0, 3000), base=(-800, 1500), style="DIM-EV")
    dims = _dimensions(dwg)
    assert len(dims) == 1
    assert dims[0].dxf.dimstyle == "DIM-EV"


def test_dimension_block_is_created():
    dwg = cadgb.new_document(100)
    dwg.sheet().hdim((0, 0), (12000, 0), base=(6000, -1500))
    blocks = [block.name for block in dwg.doc.blocks if block.name.startswith("*D")]
    assert len(blocks) == 1


def test_three_dimension_kinds():
    dwg = cadgb.new_document(100)
    sheet = dwg.sheet()
    sheet.hdim((0, 0), (6000, 0), base=(3000, -1200))
    sheet.vdim((0, 0), (0, 4000), base=(-1200, 2000))
    sheet.rdim((3000, 2000), 500, (3600, 2600))
    assert len(_dimensions(dwg)) == 3
    info = dwg.inspect()
    assert info["dimensions"] == 3
    assert info["dim_blocks"] == 3
