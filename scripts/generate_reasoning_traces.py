"""Generate complete human-readable reasoning traces for SAMP scenarios."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reasoning_trace import generate_all_reasoning_traces, generate_reasoning_trace


def main() -> None:
    if len(sys.argv) > 1:
        outputs = {Path(sys.argv[1]).stem: generate_reasoning_trace(sys.argv[1])}
    else:
        outputs = generate_all_reasoning_traces()

    for scenario_name, paths in outputs.items():
        print(f"{scenario_name}: {paths['markdown']}")


if __name__ == "__main__":
    main()
