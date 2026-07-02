"""Run the SAMP checkout incident scenario."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from evaluator import Evaluator


def main() -> None:
    evaluator, observations = Evaluator.from_yaml("scenarios/checkout_incident.yaml")
    hypotheses = evaluator.evaluate(observations)

    for index, hypothesis in enumerate(hypotheses, start=1):
        print(f"{index}. {hypothesis.service_id}: {hypothesis.score}")
        print(f"   {hypothesis.explanation}")


if __name__ == "__main__":
    main()
