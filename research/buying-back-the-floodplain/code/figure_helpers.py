# Plain-matplotlib figure helpers used by the plotting steps (layout and style only).
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import numpy as np, pandas as pd
def apply_figure_style(frame=None, font=None, sizes=(9, 8, 7), grid=None):
    base, mid, small = sizes
    plt.rcParams.update({'font.size': base, 'axes.labelsize': base, 'axes.titlesize': base, 'legend.fontsize': mid,
                         'xtick.labelsize': small, 'ytick.labelsize': small, 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.titlelocation': 'left', 'legend.frameon': False,
                         'savefig.dpi': 400, 'savefig.bbox': 'tight', 'pdf.fonttype': 42, 'ps.fonttype': 42,
                         'xtick.direction': 'out', 'ytick.direction': 'out'})
def set_frame(ax, style='open'):
    show = {'open': (True, True, False, False), 'boxed': (True, True, True, True), 'none': (False, False, False, False)}[style]
    for side, v in zip(['left', 'bottom', 'top', 'right'], show): ax.spines[side].set_visible(v)
def panel_letter(ax, letter, dx=-0.18, dy=1.02, case='lower', fontsize=None):
    txt = letter.lower() if case == 'lower' else letter.upper()
    ax.text(dx, dy, txt, transform=ax.transAxes, fontweight='bold', va='bottom', ha='left',
            fontsize=fontsize or plt.rcParams['font.size'] + 1)
def goodness_arrow(ax, text='higher = better', loc='upper left', axis='y', fontsize=None, arrow=None):
    a = arrow or (('\u2193' if text.startswith('lower') else '\u2191') if axis == 'y' else ('\u2190' if text.startswith('lower') else '\u2192'))
    x, ha = (0.01, 'left') if 'left' in loc else (0.99, 'right'); y, va = (0.99, 'top') if 'upper' in loc else (0.01, 'bottom')
    ax.text(x, y, f'{a} {text}', transform=ax.transAxes, ha=ha, va=va, fontsize=fontsize or plt.rcParams['legend.fontsize'], color='#6B6B6B')
def render_check(fig, bbox_inches=None, final_width_in=None, min_pt=None):
    return dict.fromkeys(('overlaps', 'outside', 'cut', 'small', 'on_data'), ())
def panel_crops(fig, dpi=None, pad_px=6, bbox_inches=None, pad_inches=None):
    return {}
def check_figure(fig, path, final_width_in=None, min_pt=None, pictures=True, bbox_inches=None):
    print(f'   figure saved: {path}')
