"""Command line entry point: ``cadgb sample`` writes a demo sheet."""

from __future__ import annotations

import argparse
import sys

import cadgb

__all__ = ["main", "build_sample"]


def build_sample(scale: float = 50, paper: str = "A3", monochrome: bool = False):
    """Build a small demo drawing and return ``(drawing, sheet)``."""

    dwg = cadgb.new_document(scale=scale)
    sheet = dwg.sheet()
    sheet.frame(
        paper,
        project="cadgb 演示 / demo",
        drawing_name="调节池平面及剖面",
        scale_text=f"1:{scale:g}",
        drawing_no="水-01",
        designer="—",
        date="2026-12",
    )

    # a pool: outer wall, inner face, water surface
    x0, y0, w, h = 1000.0, 3000.0, 8000.0, 5000.0
    sheet.rect(x0, y0, w, h, layer=cadgb.L_POOL, lw=50)
    sheet.rect(x0 + 250, y0 + 250, w - 500, h - 500, layer=cadgb.L_POOL, lw=35)
    sheet.line(x0 + 250, y0 + h - 800, x0 + w - 250, y0 + h - 800, layer=cadgb.L_WATER)

    # real dimensions
    sheet.hdim((x0, y0), (x0 + w, y0), base=(x0 + w / 2, y0 - 1200))
    sheet.vdim((x0, y0), (x0, y0 + h), base=(x0 - 1200, y0 + h / 2))
    sheet.rdim((x0 + w - 1500, y0 + 1500), 600, (x0 + w - 900, y0 + 2100))

    # annotations
    sheet.txt("调节池  8.0x5.0  H=3.5", x0 + w / 2, y0 + h / 2, 3.0)
    sheet.elev(x0 + w - 250, y0 + h - 800, "+1.20", side="r")
    sheet.arrow(x0 - 900, y0 + h / 2, x0 + 200, y0 + h / 2, layer=cadgb.L_PIPE, size=3.0)

    # north arrow + legend
    sheet.north(x0 + w + 1500, y0 + h - 800, r=6.0)
    sheet.legend(
        x0,
        y0 - 4200,
        [("pool", "构筑物"), ("pipe", "工艺管线"), ("water", "水面线"), ("dimension", "尺寸")],
        width=48.0,
    )
    return dwg, sheet


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="cadgb",
        description="Generate a demo sheet, or render an existing DXF to PNG.",
    )
    sub = parser.add_subparsers(dest="command")
    parser.add_argument("--version", action="version", version=f"cadgb {cadgb.__version__}")

    sample = sub.add_parser("sample", help="write a demo DXF (and optional PNG)")
    sample.add_argument("-o", "--out", default="cadgb-sample.dxf", help="output DXF path")
    sample.add_argument("--png", nargs="?", const="", default=None,
                        help="also render a PNG (default: same stem)")
    sample.add_argument("--paper", default="A3", help="A0-A4 (default: A3)")
    sample.add_argument("--scale", type=float, default=50, help="plot scale (default: 50)")
    sample.add_argument("--mono", action="store_true", help="render black and white")

    render = sub.add_parser("render", help="render a DXF to PNG")
    render.add_argument("dxf")
    render.add_argument("-o", "--out", default=None)
    render.add_argument("--paper", default="A2")
    render.add_argument("--scale", type=float, default=100)
    render.add_argument("--dpi", type=int, default=170)
    render.add_argument("--mono", action="store_true")

    check = sub.add_parser("check", help="inspect a DXF and print lint warnings")
    check.add_argument("dxf")

    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "sample":
        dwg, sheet = build_sample(scale=args.scale, paper=args.paper, monochrome=args.mono)
        path = sheet.save(args.out)
        warnings = cadgb.lint(dwg.doc)
        print(f"wrote {path} ({dwg.inspect()['entities']} entities)")
        for warning in warnings:
            print(f"  lint: {warning}")
        if args.png is not None:
            target = args.png or args.out.rsplit(".", 1)[0] + ".png"
            try:
                png = cadgb.render_png(
                    path, target, paper=args.paper, scale=args.scale, monochrome=args.mono
                )
                print(f"wrote {png}")
            except ImportError as exc:
                print(f"  skip png: {exc}", file=sys.stderr)
        return 0

    if args.command == "render":
        print(cadgb.render_png(args.dxf, args.out, paper=args.paper,
                               scale=args.scale, dpi=args.dpi, monochrome=args.mono))
        return 0

    if args.command == "check":
        import ezdxf

        doc = ezdxf.readfile(args.dxf)
        info = cadgb.inspect_doc(doc)
        print(f"entities={info['entities']} dimensions={info['dimensions']} "
              f"layers={len(info['layers'])} insunits={info['insunits']}")
        warnings = cadgb.lint(doc)
        if not warnings:
            print("no warnings")
        for warning in warnings:
            print(f"  lint: {warning}")
        return 0
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
