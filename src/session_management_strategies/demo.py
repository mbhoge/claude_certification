from __future__ import annotations

from session_management_strategies.pipeline import SessionStrategyPipeline


def main() -> None:
    result = SessionStrategyPipeline().run()

    print("# Session Management Strategies Demo")
    print(f"Named session: {result.initial_session.name}")
    print(f"Session id: {result.initial_session.session_id}")
    print(f"Initial files analyzed: {len(result.initial_session.tool_results)}")
    print(f"Structured summary items: {len(result.summary.items)}")
    print(f"Changed files: {', '.join(result.fixes.changed_files)}")

    print()
    print("## Stale Resume Advice")
    for item in result.stale_resume.advice:
        stale = "stale" if item.stale else "current"
        print(f"- {item.file_name} [{stale}]: {item.message}")
        print(f"  Evidence: {item.evidence}")

    print()
    print("## Fresh Summary-Injection Advice")
    for item in result.fresh_start.advice:
        print(f"- {item.file_name}: {item.message}")

    print()
    print("| Metric | Resume | Fresh start |")
    print("| --- | ---: | ---: |")
    print(
        f"| Contradictory or outdated advice | "
        f"{result.comparison.stale_contradiction_count} | {result.fresh_start.contradiction_count} |"
    )
    print(
        f"| Files re-analyzed | "
        f"{len(result.comparison.resume_reanalyzed_files)} | {len(result.comparison.fresh_reanalyzed_files)} |"
    )
    print()
    print(f"Verdict: {result.comparison.verdict}")


if __name__ == "__main__":
    main()
