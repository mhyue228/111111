import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'font.size': 8,
})

fig, ax = plt.subplots(1, 1, figsize=(5.5, 3.8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis('off')

box_style = dict(boxstyle='round,pad=0.3', facecolor='#f0f4ff', edgecolor='#2c3e50', linewidth=1.2)
box_style_opt = dict(boxstyle='round,pad=0.3', facecolor='#fff3e0', edgecolor='#e67e22', linewidth=1.2)
box_style_blue = dict(boxstyle='round,pad=0.3', facecolor='#e8f8f5', edgecolor='#2ecc71', linewidth=1.2)

def add_box(x, y, w, h, text, style=box_style, fsize=7):
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fsize,
            fontweight='bold', bbox=style, transform=ax.transData)

def add_arrow(x1, y1, x2, y2, label='', color='#7f8c8d'):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='->', color=color, lw=1.2))
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my - 0.15, label, ha='center', va='top', fontsize=5.5, color=color,
                style='italic')

add_box(3.5, 6.5, 3, 0.8, 'Cloud Layer\nThingsBoard + Flask Proxy + PWA', style=box_style, fsize=6.5)

add_box(3.5, 4.5, 3, 0.8, 'Edge / Gateway Layer\nWi-Fi Router (802.11n)', style=box_style_blue, fsize=6.5)

add_box(3.5, 2.0, 3, 1.2, 'End-Device Layer\nESP32 + HC-SR04 Ultrasonic Sensor\n(5-sample median filter, MQTT/TLS)', style=box_style, fsize=6)

add_arrow(5, 3.2, 5, 4.5, 'MQTT/TLS (port 8883)')

add_arrow(5, 5.3, 5, 6.5, 'HTTP/REST + WebSocket')

add_box(0.3, 6.2, 2.5, 0.7, 'Occupancy Prediction\n(LSTM / ARIMA / SMA)', style=box_style_opt, fsize=6)

add_box(0.3, 5.0, 2.5, 0.7, 'Adaptive Energy\nScheduler (Duty-Cycle)', style=box_style_opt, fsize=6)

add_box(0.3, 3.8, 2.5, 0.7, 'Dynamic Pricing\nController (Tiered/Linear)', style=box_style_opt, fsize=6)

add_box(0.3, 2.6, 2.5, 0.7, 'Security Hardening\n(Token → mTLS)', style=box_style_opt, fsize=6)

ax.annotate('', xy=(3.5, 6.5), xytext=(2.8, 6.5),
            arrowprops=dict(arrowstyle='->', color='#e67e22', lw=1, linestyle='--'))
ax.annotate('', xy=(3.5, 5.3), xytext=(2.8, 5.3),
            arrowprops=dict(arrowstyle='->', color='#e67e22', lw=1, linestyle='--'))
ax.annotate('', xy=(3.5, 4.1), xytext=(2.8, 4.1),
            arrowprops=dict(arrowstyle='->', color='#e67e22', lw=1, linestyle='--'))
ax.annotate('', xy=(3.5, 2.9), xytext=(2.8, 2.9),
            arrowprops=dict(arrowstyle='->', color='#e67e22', lw=1, linestyle='--'))

ax.text(0.7, 7.05, 'Proposed Optimisation Modules',
        fontsize=6.5, fontweight='bold', color='#e67e22', style='italic')

ax.text(4.5, 1.2, 'CW1 Baseline Architecture',
        fontsize=6.5, fontweight='bold', color='#2c3e50', style='italic')

ax.text(0.3, 7.7, 'Fig. 1. Three-layer IoT smart parking architecture with proposed optimisation modules.',
        fontsize=8, fontweight='bold')

plt.tight_layout(pad=0.5)
output_path = os.path.join(os.path.dirname(__file__), 'fig1_architecture.pdf')
fig.savefig(output_path, dpi=200, bbox_inches='tight', pad_inches=0.1)
output_png = os.path.join(os.path.dirname(__file__), 'fig1_architecture.png')
fig.savefig(output_png, dpi=200, bbox_inches='tight', pad_inches=0.1)
plt.close()
print(f'Fig 1 saved: {output_path}')
