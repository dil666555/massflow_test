import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.ticker as ticker
from tests.pipeline_outcome import TIME_DATA, MEMORY_DATA


FIGURE_SIZE = (3.6, 6)  # 画布尺寸
BAR_WIDTH = 0.4      # 柱子粗细
BAR_GAP = 0.0         # 同组柱子间距
FONT_FAMILY = 'Arial' # 字体类型
FONT_SIZE = 10        # 字体大小


def _ratio(c, m):
    if m == 0:
        return float('inf')
    return c / m


def format_ratio_label(h):
    if abs(h - 1.0) < 1e-5:
        return '1.0x'

    elif 0.95 <= h < 1.05:
        label = f'{h:.2f}x'
        if label == '1.00x':
            return '1.0x'
        return label

    else:
        return f'{h:.1f}x'


def _slugify(value):
    return value.lower().replace(' ', '_').replace('–', '_').replace('—', '_')


def plot_comparison(
    data,
    data_label,
    stage, method,
    save_name,
    output_dir='./images-compare',
    use_log_scale=False
):
    """Plot one Cardinal/MassFlow comparison for one preprocessing method."""
    scales = ['min', 'mid', 'max', 'ultra']
    x = np.arange(len(scales))

    plt.rcParams['font.family'] = FONT_FAMILY
    plt.rcParams['font.size'] = FONT_SIZE

    cardinal_ratios = [_ratio(*data[scale]) for scale in scales]
    global_max = max([1.0, *cardinal_ratios]) if cardinal_ratios else 2

    fig, ax = plt.subplots(figsize=FIGURE_SIZE)

    if use_log_scale:
        ax.set_yscale('log')
        ax.set_ylim(0.5, global_max * 3.0)
        ax.yaxis.set_minor_locator(ticker.NullLocator())
    else:
        ax.set_ylim(0, global_max * 1.15)

    massflow_ratios = [1.0] * len(scales)
    bar_offset = (BAR_WIDTH + BAR_GAP) / 2

    bars_m = ax.bar(x - bar_offset, massflow_ratios, BAR_WIDTH,
                    color="#B6E3F8", label='MassFlow',
                    edgecolor='white', linewidth=0.6)
    bars_c = ax.bar(x + bar_offset, cardinal_ratios, BAR_WIDTH,
                    color="#F7BDBC", label='Cardinal',
                    edgecolor='white', linewidth=0.6)

    label_off = (
        1.08
        if use_log_scale
        else global_max * 0.02
    )
    for bars in (bars_m, bars_c):
        for bar in bars:
            h = bar.get_height()
            y = h * label_off if use_log_scale else h + label_off
            ax.text(bar.get_x() + bar.get_width() / 2, y,
                    format_ratio_label(h), ha='center',
                    va='bottom', fontsize=FONT_SIZE)

    ax.set_xticks(x)
    ax.set_xticklabels(['Min', 'Mid', 'Max', 'Ultra'])
    ax.set_ylabel(f'{data_label} — Relative Ratio')

    if use_log_scale:
        ax.yaxis.set_minor_locator(ticker.NullLocator())

    for spine in ('top', 'right'):
        ax.spines[spine].set_visible(False)

    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0.88),
               ncol=2, frameon=False, fontsize=FONT_SIZE)

    fig.suptitle(f'{data_label} — {stage} ({method})', fontweight='bold',
                 fontsize=FONT_SIZE, y=0.98)
    plt.tight_layout(rect=(0, 0, 1, 0.82))

    os.makedirs(output_dir, exist_ok=True)

    png_path = os.path.join(output_dir, f'{save_name}.png')
    fig.savefig(png_path, dpi=300, bbox_inches='tight')
    print(f'Figure saved to {png_path}')

    svg_path = os.path.join(output_dir, f'{save_name}.svg')
    fig.savefig(svg_path, format='svg', bbox_inches='tight')
    print(f'Figure saved to {svg_path}')

    plt.close(fig)


def plot_all_comparisons(output_dir='./images-compare', use_log_scale=True):
    """Plot every preprocessing method as an independent comparison figure."""
    for data_label, metric_data in (('Time', TIME_DATA), ('Memory', MEMORY_DATA)):
        for stage, stage_data in metric_data.items():
            stage_output_dir = os.path.join(output_dir, _slugify(stage))
            for method, method_data in stage_data.items():
                save_name = f'{_slugify(stage)}_{_slugify(method)}_{data_label.lower()}'
                plot_comparison(
                    method_data,
                    data_label,
                    stage,
                    method,
                    save_name,
                    stage_output_dir,
                    use_log_scale=use_log_scale,
                )


if __name__ == '__main__':
    plot_all_comparisons()
