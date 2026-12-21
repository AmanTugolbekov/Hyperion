# -*- coding: utf-8 -*-
"""Draws the nine-byte control frame for section 6.3.

The report explains the frame in prose and then shows the encoder, but a
reader who has not seen the protocol has nothing to picture.

The bytes are laid out down the page rather than across it. A row of nine
cells across a 15 cm page leaves about 1.7 cm per cell, which is not enough
for a word like "throttle" at a size anyone can read; stacking them gives
every field room for its real name.
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

NAVY = '#001F5B'
CRIMSON = '#C70017'
GREY = '#4A4A4A'
FIXED = '#E8ECF4'
OPEN = '#FFFFFF'
CHECK = '#FBE9EA'

# offset, field, value, what it is, fill
BYTES = [
    (0, 'header', '0x03', 'constant, marks the start of a frame', FIXED),
    (1, 'header', '0x66', 'constant', FIXED),
    (2, 'roll', '1 to 255', 'left and right, 128 is centred', OPEN),
    (3, 'pitch', '1 to 255', 'forward and back, 128 is centred', OPEN),
    (4, 'throttle', '1 to 255', 'climb and descend, 128 holds height', OPEN),
    (5, 'yaw', '1 to 255', 'turn, 128 is centred', OPEN),
    (6, 'flags', 'bit field', 'take-off, land, stop, flip, headless', OPEN),
    (7, 'checksum', 'XOR', 'bytes 2 to 6, combined with exclusive OR', CHECK),
    (8, 'trailer', '0x99', 'constant, marks the end of a frame', FIXED),
]

ROW_H = 5.6
TOP = 57.0
X_OFF, X_FIELD, X_VALUE, X_NOTE = 2.0, 11.0, 28.5, 45.0
RIGHT = 99.0

fig, ax = plt.subplots(figsize=(6.9, 3.0), dpi=400)
ax.set_xlim(0, 100)
ax.set_ylim(-1, 62)
ax.axis('off')

HEAD_PT, BODY_PT = 8.6, 9.0

for x, title in ((X_OFF, 'byte'), (X_FIELD, 'field'), (X_VALUE, 'value'),
                 (X_NOTE, 'what it carries')):
    ax.text(x, TOP + 2.0, title, ha='left', va='bottom', fontsize=HEAD_PT,
            color=GREY, family='serif', style='italic')

for i, (offset, field, value, note, fill) in enumerate(BYTES):
    y = TOP - (i + 1) * ROW_H
    edge = CRIMSON if offset == 7 else NAVY
    ax.add_patch(Rectangle((X_FIELD - 1.0, y), RIGHT - X_FIELD + 1.0, ROW_H,
                           linewidth=0.9, edgecolor='#BBBBBB',
                           facecolor=fill))
    ax.add_patch(Rectangle((X_FIELD - 1.0, y), 1.1, ROW_H, linewidth=0,
                           facecolor=edge))
    mid = y + ROW_H / 2
    ax.text(X_OFF + 2.6, mid, str(offset), ha='center', va='center',
            fontsize=BODY_PT, color=GREY, family='serif')
    ax.text(X_FIELD + 1.0, mid, field, ha='left', va='center',
            fontsize=BODY_PT, fontweight='bold', color=edge, family='serif')
    ax.text(X_VALUE, mid, value, ha='left', va='center', fontsize=BODY_PT,
            color='#1A1A1A', family='serif')
    ax.text(X_NOTE, mid, note, ha='left', va='center', fontsize=BODY_PT,
            color='#1A1A1A', family='serif')

# The span the checksum covers. The bracket runs down the gutter between
# the byte numbers and the rows, not over them, and the arrow leaves its
# bottom end: starting it from the middle of the span made it look as
# though the checksum began at byte 5.
def row_bounds(offset):
    """Bottom and top of the row for this byte offset."""
    index = next(i for i, b in enumerate(BYTES) if b[0] == offset)
    return TOP - (index + 1) * ROW_H, TOP - index * ROW_H


ROWS_LEFT = X_FIELD - 1.0
BRACKET_X = ROWS_LEFT - 2.4
TICK_X = ROWS_LEFT - 0.4

y_top = row_bounds(2)[1]
y_bot = row_bounds(6)[0]
target = sum(row_bounds(7)) / 2
assert BRACKET_X < ROWS_LEFT and TICK_X < ROWS_LEFT, 'bracket overlaps rows'
assert y_top > y_bot > target, 'bracket does not run from byte 2 to byte 6'

ax.plot([TICK_X, BRACKET_X, BRACKET_X, TICK_X],
        [y_top, y_top, y_bot, y_bot], color=CRIMSON, linewidth=1.1)
ax.plot([BRACKET_X, BRACKET_X], [y_bot, target], color=CRIMSON,
        linewidth=1.1)
ax.annotate('', xy=(ROWS_LEFT - 0.2, target), xytext=(BRACKET_X, target),
            arrowprops=dict(arrowstyle='-|>', color=CRIMSON, linewidth=1.1,
                            shrinkA=0, shrinkB=0))

ax.text(X_FIELD - 1.0, -0.4,
        'Sent to UDP port 7099 every 40 ms, moving sticks or not.',
        ha='left', va='bottom', fontsize=BODY_PT - 0.4, color=GREY,
        family='serif', style='italic')

# Nothing may run past the drawing; see make_figure1.py for why this check
# exists.
fig.canvas.draw()
inv = ax.transData.inverted()
bad = []
for text in ax.texts:
    bb = text.get_window_extent(fig.canvas.get_renderer())
    (x0, _), (x1, _) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    if x0 < 0.3 or x1 > RIGHT + 0.3:
        bad.append((text.get_text(), round(x0, 1), round(x1, 1)))
if bad:
    for label, x0, x1 in bad:
        print(f'OVERFLOW {x0}..{x1} {label!r}')
    raise SystemExit('figure not written: text runs outside the drawing')

fig.savefig('figures/fig_frame_layout.png', bbox_inches='tight', dpi=400,
            facecolor='white')
print('wrote figures/fig_frame_layout.png')
