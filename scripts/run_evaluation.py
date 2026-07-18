"""Generate research-report evaluation artifacts for a SAMP scenario."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from research_evaluation import evaluate_scenario, evaluate_scenarios


def main() -> None:
    if len(sys.argv) > 1:
        results = [evaluate_scenario(sys.argv[1])]
    else:
        scenario_paths = sorted(Path("scenarios").glob("*.yaml"))
        results = evaluate_scenarios(scenario_paths)

    for result in results:
        print(f"JSON: {result['outputs']['json']}")
        print(f"Markdown: {result['outputs']['markdown']}")


if __name__ == "__main__":
    main()
