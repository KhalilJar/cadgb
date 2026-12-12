# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-12

### Added

- `new_document(scale)` — millimetre units, scale-aware `$LTSCALE`/`$DIMSCALE`,
  text style with a TTF font, and one dimension style per configured factor
  (`DIM` = 1.0, `DIM-EV` = 0.5 for exaggerated vertical axes).
- `layers` — 14-layer palette with ACI colours, linetypes, lineweights and
  descriptions; fully replaceable via `layers=[...]`.
- `Sheet` facade — `line`, `pline`, `rect`, `circle`, `solid_hatch`,
  `pattern_hatch`, `txt`, `mtext`, `hdim`, `vdim`, `rdim`, `elev`, `arrow`,
  `north`, `legend`, `frame`, `title`, `save`.
- `frame` — A0–A4 trimmed sheets with binding margin (25 mm) and inner frame
  (10 mm), GB/T 10609.1-style 180×40 title block, fillable fields.
- `symbols` — GB/T 50001 elevation mark (either side, optional flip), filled
  flow arrow, north arrow, legend with eight marker kinds.
- `render_png` — matplotlib preview in colour or monochrome (optional extra).
- `inspect_doc` / `inspect_dxf` / `lint` — entity and dimension statistics plus
  warnings for fake dimensions, single-colour layers and SHX fonts that cannot
  render CJK text.
- CLI: `cadgb sample`, `cadgb check`, `cadgb render`, and `python -m cadgb`.
- Test suite (37 tests) covering frame geometry, dimension entities, symbols,
  DXF round-trip and the CLI.
