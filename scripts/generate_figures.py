"""Generate publication-oriented figures for SAMP scenarios."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from visualization import generate_all_figures, generate_scenario_figures


def main() -> None:
    if len(sys.argv) > 1:
        outputs = {Path(sys.argv[1]).stem: generate_scenario_figures(sys.argv[1])}
    else:
        outputs = generate_all_figures()

    for scenario_name, figures in outputs.items():
        print(scenario_name)
        for figure_name, paths in figures.items():
            print(f"  {figure_name}: {', '.join(paths)}")


if __name__ == "__main__":
    main()
