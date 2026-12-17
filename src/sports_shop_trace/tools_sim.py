from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any

from sports_shop_trace.models import EditOutcome, ToolCallRecord


class ToolSimulator:
    """Offline Grep/Glob/Read/Edit/Write with PreToolUse-style logging."""

    def __init__(self, project_root: Path, tool_log: Path) -> None:
        self.project_root = project_root
        self.tool_log = tool_log
        self.tool_log.parent.mkdir(parents=True, exist_ok=True)
        self.tool_log.write_text("", encoding="utf-8")
        self.calls: list[ToolCallRecord] = []

    def _log(self, tool_name: str, tool_input: dict[str, Any]) -> None:
        line = f"{tool_name} {json.dumps(tool_input, sort_keys=True)}\n"
        with self.tool_log.open("a", encoding="utf-8") as handle:
            handle.write(line)

    def _record(
        self,
        tool_name: str,
        tool_input: dict[str, Any],
        result: Any,
        *,
        ok: bool = True,
        error: str | None = None,
    ) -> ToolCallRecord:
        self._log(tool_name, tool_input)
        record = ToolCallRecord(
            tool_name=tool_name,  # type: ignore[arg-type]
            tool_input=tool_input,
            result=result,
            ok=ok,
            error=error,
        )
        self.calls.append(record)
        return record

    def grep(self, pattern: str, path: str = ".") -> ToolCallRecord:
        root = self.project_root / path
        regex = re.compile(pattern)
        matches: list[dict[str, Any]] = []
        for file_path in sorted(root.rglob("*")):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() not in {".ts", ".tsx", ".js", ".jsx", ".json", ".mjs", ".md"}:
                # Still search text-like files; skip binary-ish by decoding errors.
                pass
            try:
                text = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for line_no, line in enumerate(text.splitlines(), start=1):
                if regex.search(line):
                    matches.append(
                        {
                            "path": file_path.relative_to(self.project_root).as_posix(),
                            "line": line_no,
                            "text": line.strip(),
                        }
                    )
        return self._record("Grep", {"pattern": pattern, "path": path}, matches)

    def glob(self, pattern: str) -> ToolCallRecord:
        matches = sorted(
            path.relative_to(self.project_root).as_posix()
            for path in self.project_root.glob(pattern)
            if path.is_file()
        )
        # Also support **/ patterns via rglob when needed
        if not matches and "**" in pattern:
            suffix = pattern.split("**/", 1)[-1]
            matches = sorted(
                path.relative_to(self.project_root).as_posix()
                for path in self.project_root.rglob(suffix)
                if path.is_file()
            )
        return self._record("Glob", {"pattern": pattern}, matches)

    def read(self, file_path: str) -> ToolCallRecord:
        target = self.project_root / file_path
        content = target.read_text(encoding="utf-8")
        return self._record("Read", {"file_path": file_path}, content)

    def edit(
        self,
        file_path: str,
        old_string: str,
        new_string: str,
        *,
        replace_all: bool = False,
    ) -> ToolCallRecord:
        target = self.project_root / file_path
        content = target.read_text(encoding="utf-8")
        match_count = content.count(old_string)
        tool_input = {
            "file_path": file_path,
            "old_string": old_string,
            "new_string": new_string,
            "replace_all": replace_all,
        }

        if match_count == 0:
            outcome = EditOutcome(
                path=file_path,
                ok=False,
                match_count=0,
                error="old_string not found",
            )
            return self._record("Edit", tool_input, outcome, ok=False, error=outcome.error)

        if match_count > 1 and not replace_all:
            outcome = EditOutcome(
                path=file_path,
                ok=False,
                match_count=match_count,
                error=(
                    "old_string matched multiple times; provide longer context or "
                    "set replace_all=true. Exam fallback: Read + Write."
                ),
            )
            return self._record("Edit", tool_input, outcome, ok=False, error=outcome.error)

        if replace_all:
            updated = content.replace(old_string, new_string)
        else:
            updated = content.replace(old_string, new_string, 1)
        target.write_text(updated, encoding="utf-8")
        outcome = EditOutcome(path=file_path, ok=True, match_count=match_count)
        return self._record("Edit", tool_input, outcome)

    def write(self, file_path: str, content: str) -> ToolCallRecord:
        target = self.project_root / file_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return self._record("Write", {"file_path": file_path, "content": content}, {"ok": True})

    def log_lines(self) -> tuple[str, ...]:
        text = self.tool_log.read_text(encoding="utf-8")
        return tuple(line for line in text.splitlines() if line.strip())


def copy_sports_shop(source: Path, destination: Path) -> Path:
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(source, destination)
    return destination
