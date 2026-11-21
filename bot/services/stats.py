import io
from datetime import date, timedelta

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render_progress_chart(habits_data: list[tuple[str, set[str]]], days: int = 30) -> io.BytesIO:
    today = date.today()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]
    grid = [[1 if d in log_dates else 0 for d in dates] for _, log_dates in habits_data]

    fig_height = max(2.5, 0.7 * len(habits_data) + 1.5)
    fig, ax = plt.subplots(figsize=(11, fig_height))
    ax.imshow(grid, aspect="auto", cmap="Greens", vmin=0, vmax=1)

    ax.set_yticks(range(len(habits_data)))
    ax.set_yticklabels([name[:25] for name, _ in habits_data], fontsize=9)
    tick_positions = list(range(0, days, 5))
    ax.set_xticks(tick_positions)
    ax.set_xticklabels(
        [(today - timedelta(days=days - 1 - p)).strftime("%d.%m") for p in tick_positions],
        fontsize=8,
    )
    ax.set_title(f"Прогресс за последние {days} дней", fontsize=11)
    ax.set_xlabel("")
    for edge in ("top", "right", "left", "bottom"):
        ax.spines[edge].set_visible(False)

    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=120)
    plt.close(fig)
    buffer.seek(0)
    return buffer
