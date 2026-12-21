"""Draws Figure 1, the system architecture, for the project report."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

NAVY = '#001F5B'
CRIMSON = '#C70017'
GREY = '#5A5A5A'
LIGHT = '#F2F4F8'

fig, ax = plt.subplots(figsize=(9.2, 5.0), dpi=400)
ax.set_xlim(0, 100)
ax.set_ylim(-1, 56)
ax.axis('off')


def box(x, y, w, h, title, lines, edge=NAVY, face='white', lw=1.4):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle='round,pad=0.5,rounding_size=1.2',
        linewidth=lw, edgecolor=edge, facecolor=face))
    ax.text(x + w / 2, y + h - 3.4, title, ha='center', va='top',
            fontsize=10.5, fontweight='bold', color=edge, family='serif')
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 7.6 - i * 3.5, line, ha='center', va='top',
                fontsize=8.6, color='#222222', family='serif')


def arrow(x1, y1, x2, y2, label, color=NAVY, offset=1.6, style='-|>'):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle=style, mutation_scale=12,
        linewidth=1.2, color=color, shrinkA=0, shrinkB=0))
    ax.text((x1 + x2) / 2, (y1 + y2) / 2 + offset, label, ha='center',
            va='bottom', fontsize=8.2, color=color, family='serif')


# Ground station and aircraft.
box(3, 26, 30, 26, 'Ground station',
    ['Android phone, Flutter', 'sticks and buttons',
     'FPV video, still capture', 'link watchdog'])
box(67, 26, 30, 26, 'Aircraft',
    ['E88 Pro quadcopter', 'flight control board', 'camera',
     'gripper — not built'], edge=GREY)

# The three links between them.
arrow(33, 46, 67, 46, 'control frames, UDP 7099, 25 Hz')
arrow(67, 38, 33, 38, 'RTSP / MJPEG video, TCP 7070', color=GREY)
arrow(67, 30, 33, 30, 'status reply, UDP — liveness only', color=GREY)

# The contract that binds the two sides.
box(27, 8, 46, 13, 'Protocol contract  ·  docs/PROTOCOL.md v1.0',
    ['reference codec + vectors.json',
     'both sides test against the same vectors'],
    edge=CRIMSON, face=LIGHT)

ax.add_patch(FancyArrowPatch((18, 26), (18, 14.5), arrowstyle='-',
                             linewidth=1.0, color=CRIMSON, linestyle=(0, (4, 3))))
ax.add_patch(FancyArrowPatch((18, 14.5), (27, 14.5), arrowstyle='-|>',
                             mutation_scale=11, linewidth=1.0, color=CRIMSON,
                             linestyle=(0, (4, 3))))
ax.add_patch(FancyArrowPatch((82, 26), (82, 14.5), arrowstyle='-',
                             linewidth=1.0, color=CRIMSON, linestyle=(0, (4, 3))))
ax.add_patch(FancyArrowPatch((82, 14.5), (73, 14.5), arrowstyle='-|>',
                             mutation_scale=11, linewidth=1.0, color=CRIMSON,
                             linestyle=(0, (4, 3))))

# The trainer stands apart: it never talks to the aircraft.
ax.add_patch(FancyBboxPatch(
    (3, 0.0), 28, 7.0, boxstyle='round,pad=0.5,rounding_size=1.2',
    linewidth=1.0, edgecolor=GREY, facecolor='white'))
ax.text(17, 3.5, 'Flight trainer (browser)', ha='center', va='center',
        fontsize=10.0, fontweight='bold', color=GREY, family='serif')
ax.text(33, 3.5, 'separate: trains the pilot, never connected to the aircraft',
        ha='left', va='center', fontsize=8.2, color=GREY, family='serif',
        style='italic')

fig.savefig('figures/fig_architecture.png', bbox_inches='tight', dpi=400,
            facecolor='white')
print('wrote figures/fig_architecture.png')
