from __future__ import annotations

import argparse
import json

from research_coordinator.coordinator import ResearchCoordinator


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a hub-and-spoke Claude research coordinator."
    )
    parser.add_argument(
        "--topic",
        required=True,
        help="Broad research topic to investigate.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Use deterministic local subagents instead of the Anthropic API.",
    )
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=3,
        help="Maximum refinement iterations.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the full structured report as JSON.",
    )
    args = parser.parse_args()

    if args.offline:
        coordinator = ResearchCoordinator.offline(max_iterations=args.max_iterations)
    else:
        coordinator = ResearchCoordinator(max_iterations=args.max_iterations)

    report = coordinator.research(args.topic)
    if args.json:
        print(json.dumps(report.model_dump(mode="json"), indent=2))
        return

    print(report.summary)
    print()
    print("Iteration History")
    for record in report.iteration_history:
        delegated = ", ".join(record.delegated_subtopics)
        gaps = ", ".join(record.gap_subtopics) or "none"
        print(
            f"- Iteration {record.iteration}: delegated [{delegated}], "
            f"gaps after evaluation [{gaps}], completeness {record.completeness:.0%}"
        )


if __name__ == "__main__":
    main()
