from __future__ import annotations

from structured_metadata_exercise.coordinator import StructuredMetadataCoordinator
from structured_metadata_exercise.synthesis import render_report


def main() -> None:
    coordinator = StructuredMetadataCoordinator()
    report = coordinator.research("context passing with structured metadata")
    print(render_report(report))


if __name__ == "__main__":
    main()
