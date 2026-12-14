"""
Task 6 - Test for Integrated Chart Plotter
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from task6_plotter.chart_plotter import read_rainfall_csv, plot_rainfall_chart


def run_task6_tests(output_dir):
    os.makedirs(output_dir, exist_ok=True)
    print("=== TASK 6: INTEGRATED CHART PLOTTER ===")

    csv_path = os.path.join(ROOT, "task6_plotter", "rainfall_bamenda.csv")
    months, values = read_rainfall_csv(csv_path)
    assert len(months) == 12 and len(values) == 12, "Expected 12 months of rainfall data"
    print(f"Loaded {len(months)} months from {csv_path} (peak: {months[values.index(max(values))]} = {max(values):.0f} mm)")

    out_path = os.path.join(output_dir, "task6_bamenda_rainfall_chart.png")
    canvas = plot_rainfall_chart(csv_path, out_path)
    assert os.path.exists(out_path) and os.path.getsize(out_path) > 0
    assert canvas.width == 860 and canvas.height == 540
    print(f"[PASS] Rainfall bar + line chart saved to {out_path}\n")


if __name__ == "__main__":
    run_task6_tests(os.path.join(ROOT, "output"))
