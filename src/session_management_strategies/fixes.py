from __future__ import annotations

from pathlib import Path

from session_management_strategies.models import CHANGED_FILES, FixResult


def apply_three_fixes(directory: str | Path) -> FixResult:
    root = Path(directory)
    _replace(
        root / "02_auth.ts",
        'if (user.role = "admin") {',
        'if (user.role === "admin") {',
    )
    _replace(
        root / "05_payments.ts",
        "  if (amount < 0) {\n    return true;\n  }\n  return amount > 0;",
        "  if (amount <= 0) {\n    return false;\n  }\n  return true;",
    )
    _replace(
        root / "09_reports.ts",
        "  const total = rows.reduce((sum, row) => sum + row.revenue, 0);\n  return total / rows.length;",
        "  if (rows.length === 0) {\n    return 0;\n  }\n  const total = rows.reduce((sum, row) => sum + row.revenue, 0);\n  return total / rows.length;",
    )
    return FixResult(changed_files=CHANGED_FILES)


def _replace(path: Path, old: str, new: str) -> None:
    content = path.read_text(encoding="utf-8")
    if old not in content:
        raise ValueError(f"expected snippet not found in {path.name}")
    path.write_text(content.replace(old, new), encoding="utf-8")
