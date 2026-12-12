"""Preview rendering through ezdxf's matplotlib backend (optional dependency)."""

from __future__ import annotations

from typing import Optional, Tuple

__all__ = ["render_png"]


def render_png(
    dxf_path,
    png_path=None,
    *,
    paper: str = "A2",
    dpi: int = 170,
    scale: float = 100,
    monochrome: bool = False,
    xlim: Optional[Tuple[float, float]] = None,
    ylim: Optional[Tuple[float, float]] = None,
    background: str = "white",
) -> str:
    """Render ``dxf_path`` to ``png_path`` (defaults to the same stem).

    Requires the ``render`` extra: ``pip install cadgb[render]``.
    """

    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from ezdxf.addons.drawing import Frontend, RenderContext
        from ezdxf.addons.drawing.config import ColorPolicy, Configuration
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise ImportError(
            "render_png() needs matplotlib; install it with: pip install cadgb[render]"
        ) from exc

    import ezdxf

    from .frame import PAPER_SIZES

    if paper not in PAPER_SIZES:
        raise ValueError(f"unknown paper size {paper!r}; choose from {sorted(PAPER_SIZES)}")
    w_mm, h_mm = PAPER_SIZES[paper]

    if png_path is None:
        png_path = str(dxf_path).rsplit(".", 1)[0] + ".png"

    if monochrome:
        try:
            policy = ColorPolicy.MONOCHROME_LIGHT_BG
        except AttributeError:  # older ezdxf
            policy = ColorPolicy.BLACK
    else:
        policy = ColorPolicy.COLOR_SWAP_BW

    doc = ezdxf.readfile(str(dxf_path))
    fig = plt.figure(figsize=(w_mm / 25.4, h_mm / 25.4), dpi=dpi)
    fig.patch.set_facecolor(background)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(background)
    ax.set_axis_off()

    backend = MatplotlibBackend(ax)
    Frontend(RenderContext(doc), backend,
             config=Configuration(color_policy=policy)).draw_layout(
        doc.modelspace(), finalize=False)

    ax.set_xlim(*(xlim if xlim is not None else (0, w_mm * scale)))
    ax.set_ylim(*(ylim if ylim is not None else (0, h_mm * scale)))
    ax.set_aspect("equal")
    ax.set_axis_off()
    fig.savefig(str(png_path), dpi=dpi, facecolor=background)
    plt.close(fig)
    return str(png_path)
