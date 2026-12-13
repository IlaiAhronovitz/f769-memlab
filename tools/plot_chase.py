#!/usr/bin/env python3
"""Draw docs/img/pointer-chase.svg from the published first-run table.

The figures are copied from results/run-20261120-1310.md (pointer chase, cycles per dependent load).
Standard library only: python tools/plot_chase.py
"""
from pathlib import Path

SIZES_KIB = [1, 2, 4, 8, 16, 32, 64, 128]
SERIES = [
    # name, colour, values (None = not measured: DTCM is 128 KiB, chased up to 64 KiB)
    ("SRAM1, non-cacheable (MPU)", "#257de0", [9.00] * 8),
    ("SRAM1, caches off", "#f47230", [8.00] * 8),
    ("SRAM1, I+D write-back", "#00b894", [2.00, 2.00, 2.00, 2.00, 2.00, 7.18, 8.22, 8.56]),
    ("DTCM (any configuration)", "#f2a600", [2.00] * 7 + [None]),
]
LABEL_Y = {  # label baseline per series, nudged so the three right-hand labels do not collide
    "SRAM1, non-cacheable (MPU)": -10,
    "SRAM1, caches off": 22,
    "SRAM1, I+D write-back": 4,
    "DTCM (any configuration)": 4,
}

W, H = 860, 420
LEFT, RIGHT, TOP, BOTTOM = 64, 232, 64, 56
PLOT_W, PLOT_H = W - LEFT - RIGHT, H - TOP - BOTTOM
Y_MAX = 10.0
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
FONT = "font-family=\"-apple-system,Segoe UI,Helvetica,Arial,sans-serif\""


def x_of(i: int) -> float:
    return LEFT + PLOT_W * i / (len(SIZES_KIB) - 1)


def y_of(v: float) -> float:
    return TOP + PLOT_H * (1 - v / Y_MAX)


def main() -> None:
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         'aria-label="Pointer-chase latency on the STM32F769: cycles per dependent load against working-set size">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{LEFT}" y="26" {FONT} font-size="16" font-weight="600" fill="{INK}">'
         'Latency jumps where the working set outgrows the 16 KiB D-cache</text>',
         f'<text x="{LEFT}" y="46" {FONT} font-size="12" fill="{INK2}">'
         'Pointer chase, cycles per dependent load. STM32F769NI at 216 MHz, measured 2026-11-20.</text>']
    for v in range(0, 11, 2):
        y = y_of(v)
        o.append(f'<line x1="{LEFT}" y1="{y:.1f}" x2="{LEFT + PLOT_W}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        o.append(f'<text x="{LEFT - 10}" y="{y + 4:.1f}" {FONT} font-size="12" fill="{INK2}" text-anchor="end">{v}</text>')
    for i, s in enumerate(SIZES_KIB):
        o.append(f'<text x="{x_of(i):.1f}" y="{TOP + PLOT_H + 20}" {FONT} font-size="12" fill="{INK2}" '
                 f'text-anchor="middle">{s}</text>')
    o.append(f'<text x="{LEFT + PLOT_W / 2:.1f}" y="{H - 10}" {FONT} font-size="12" fill="{INK2}" '
             'text-anchor="middle">Working set, KiB</text>')
    # the cache size, marked between nothing: it sits exactly on the 16 KiB tick
    xc = x_of(SIZES_KIB.index(16))
    o.append(f'<line x1="{xc:.1f}" y1="{TOP}" x2="{xc:.1f}" y2="{TOP + PLOT_H}" stroke="{INK2}" stroke-width="1" '
             'stroke-dasharray="4 4"/>')
    o.append(f'<text x="{xc - 8:.1f}" y="{TOP + 12}" {FONT} font-size="12" fill="{INK2}" text-anchor="end">'
             'D-cache size</text>')
    for name, colour, vals in SERIES:
        pts = [(x_of(i), y_of(v)) for i, v in enumerate(vals) if v is not None]
        path = " ".join(f"{'M' if k == 0 else 'L'}{x:.1f},{y:.1f}" for k, (x, y) in enumerate(pts))
        o.append(f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="2" stroke-linejoin="round" '
                 'stroke-linecap="round"/>')
        for x, y in pts:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{colour}" stroke="#ffffff" stroke-width="2"/>')
        lx, ly = pts[-1]
        o.append(f'<text x="{lx + 12:.1f}" y="{ly + LABEL_Y[name]:.1f}" {FONT} font-size="12" fill="{INK}">{name}</text>')
    o.append("</svg>")
    out = Path(__file__).resolve().parent.parent / "docs" / "img" / "pointer-chase.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(o) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
