"""
Master test & output runner for COME5101 Group 3 2D Graphics Toolkit.
Runs all tests for Tasks 1 through 6 and regenerates all output images and animation frames.
"""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from task1_lines.test_task1 import run_task1_tests
from task2_ellipses.test_task2 import run_task2_tests
from task3_filling.test_task3 import run_task3_tests
from task4_transformations.test_task4 import run_task4_tests
from task5_clipping.test_task5 import run_task5_tests
from task6_plotter.test_task6 import run_task6_tests


def main():
    output_dir = os.path.join(ROOT, "output")
    os.makedirs(output_dir, exist_ok=True)

    run_task1_tests(output_dir)
    run_task2_tests(output_dir)
    run_task3_tests(output_dir)
    run_task4_tests(output_dir)
    run_task5_tests(output_dir)
    run_task6_tests(output_dir)

    print("========================================")
    print("ALL TASKS 1-6 PASSED SUCCESSFULLY!")
    print("========================================")


if __name__ == "__main__":
    main()
