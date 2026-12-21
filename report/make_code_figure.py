# -*- coding: utf-8 -*-
"""Renders the code listing in section 6.3 as an image.

The report shows the encoder as a picture rather than as flowed text so that
indentation and line breaks cannot be reflowed by the word processor.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import content as C

LINES = C.CODE_LISTING.split('\n')
FONT = 11.5
LINE_H = 0.235          # inches per line
PAD = 0.22

height = len(LINES) * LINE_H + 2 * PAD
fig = plt.figure(figsize=(6.6, height), dpi=400)
fig.patch.set_facecolor('#f7f7f9')

ax = fig.add_axes([0, 0, 1, 1])
ax.axis('off')
ax.set_facecolor('#f7f7f9')

for i, line in enumerate(LINES):
    y = 1 - (PAD + (i + 0.8) * LINE_H) / height
    ax.text(0.028, y, line, fontsize=FONT, family='DejaVu Sans Mono',
            va='center', ha='left', color='#1a1a1a')

fig.savefig('figures/fig_code_listing.png', dpi=400,
            facecolor=fig.get_facecolor())
print('wrote figures/fig_code_listing.png', len(LINES), 'lines')
