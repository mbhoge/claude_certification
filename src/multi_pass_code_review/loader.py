from __future__ import annotations

from pathlib import Path

from multi_pass_code_review.models import SourceFile

SOURCE_SUFFIXES = {".js", ".ts"}
MINIMUM_SOURCE_FILES = 10


def load_source_files(directory: str | Path) -> list[SourceFile]:
    root = Path(directory)
    if not root.exists() or not root.is_dir():
        raise ValueError(f"{root} is not a readable directory")

    paths = sorted(
        path for path in root.iterdir() if path.is_file() and path.suffix in SOURCE_SUFFIXES
    )
    if len(paths) < MINIMUM_SOURCE_FILES:
        raise ValueError(
            f"expected at least {MINIMUM_SOURCE_FILES} source files, found {len(paths)}"
        )

    return [
        SourceFile(path=path, content=path.read_text(encoding="utf-8"), index=index)
        for index, path in enumerate(paths, start=1)
    ]
