"""Draws Figure 1, the system architecture, for the project report.

The figure is placed 13 cm wide in the report, so it is drawn at close to
that width: scaling a wide drawing down to fit the page is what made an
earlier version hard to read. It is also kept short enough to sit on the
page its section begins on, rather than opening one of its own.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

NAVY = '#001F5B'
CRIMSON = '#C70017'
GREY = '#4A4A4A'
LIGHT = '#F2F4F8'

TITLE_PT = 11.5
BODY_PT = 9.2
LABEL_PT = 8.8

fig, ax = plt.subplots(figsize=(7.6, 4.3), dpi=400)
ax.set_xlim(0, 100)
ax.set_ylim(-1, 56)
ax.axis('off')


# Every label drawn inside a box is remembered with that box, so the fit can
# be checked once the figure has been laid out.
BOXED = []


def box(x, y, w, h, title, lines, edge=NAVY, face='white', lw=1.6):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle='round,pad=0.5,rounding_size=1.2',
        linewidth=lw, edgecolor=edge, facecolor=face))
    BOXED.append((x, x + w, ax.text(
        x + w / 2, y + h - 2.2, title, ha='center', va='top',
        fontsize=TITLE_PT, fontweight='bold', color=edge, family='serif')))
    for i, line in enumerate(lines):
        BOXED.append((x, x + w, ax.text(
            x + w / 2, y + h - 6.4 - i * 3.5, line, ha='center', va='top',
            fontsize=BODY_PT, color='#1A1A1A', family='serif')))


def arrow(x1, y1, x2, y2, label, color=NAVY):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=13,
        linewidth=1.3, color=color, shrinkA=0, shrinkB=0))
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.4, label, ha='center',
            va='bottom', fontsize=LABEL_PT, color=color, family='serif')


# The two sides.
box(2, 33, 29, 22, 'Ground station',
    ['Android phone, Flutter', 'sticks and buttons',
     'FPV video, still capture', 'link watchdog'])
box(69, 33, 29, 22, 'Aircraft',
    ['E88 Pro quadcopter', 'flight control board', 'camera',
     'gripper: not built'], edge=GREY)

# The three links between them.
arrow(31, 50, 69, 50, 'control frames, UDP 7099, 25 Hz')
arrow(69, 43, 31, 43, 'RTSP / MJPEG video, TCP 7070', color=GREY)
arrow(69, 36.5, 31, 36.5, 'status reply, UDP: liveness only', color=GREY)

# The contract both sides are tested against. The title is kept short and
# the file name moved into the body, so nothing can run past the border.
box(17, 12, 66, 16, 'Protocol contract',
    ['docs/PROTOCOL.md v1.0',
     'reference codec and vectors.json',
     'both sides test against the same vectors'],
    edge=CRIMSON, face=LIGHT)

DASH = (0, (4, 3))
for x_side, x_in in ((14, 17), (86, 83)):
    ax.add_patch(FancyArrowPatch((x_side, 33), (x_side, 20.0),
                                 arrowstyle='-', linewidth=1.1,
                                 color=CRIMSON, linestyle=DASH))
    ax.add_patch(FancyArrowPatch((x_side, 20.0), (x_in, 20.0),
                                 arrowstyle='-|>', mutation_scale=12,
                                 linewidth=1.1, color=CRIMSON,
                                 linestyle=DASH))

# The trainer stands apart: it never talks to an aircraft.
ax.add_patch(FancyBboxPatch(
    (2, 0.0), 96, 8.0, boxstyle='round,pad=0.5,rounding_size=1.2',
    linewidth=1.1, edgecolor=GREY, facecolor='white'))
ax.text(50, 5.8, 'Flight trainer (browser)', ha='center', va='center',
        fontsize=BODY_PT + 0.6, fontweight='bold', color=GREY, family='serif')
ax.text(50, 2.2, 'separate: trains the pilot, never connected to an aircraft',
        ha='center', va='center', fontsize=BODY_PT, color=GREY,
        family='serif', style='italic')

# Every label is measured against the drawing area before the file is
# written, because text that overruns its box is only visible by eye once the
# figure is already in the report.
fig.canvas.draw()
inv = ax.transData.inverted()
overflow = []
limits = {id(t): (left + 1.5, right - 1.5) for left, right, t in BOXED}
for text in ax.texts:
    bb = text.get_window_extent(fig.canvas.get_renderer())
    (x0, _y0), (x1, _y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    low, high = limits.get(id(text), (0.5, 99.5))
    if x0 < low or x1 > high:
        overflow.append((text.get_text(), round(x0, 1), round(x1, 1)))
if overflow:
    for label, x0, x1 in overflow:
        print(f'OVERFLOW  {x0}..{x1}  {label!r}')
    raise SystemExit('figure not written: text runs outside the drawing area')

fig.savefig('figures/fig_architecture.png', bbox_inches='tight', dpi=400,
            facecolor='white')
print('wrote figures/fig_architecture.png')
