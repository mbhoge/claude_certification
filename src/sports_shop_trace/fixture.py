from __future__ import annotations

import json
from pathlib import Path

from sports_shop_trace.models import FixtureValidation

EXPECTED_FILES = (
    ".claude/settings.json",
    ".claude/hooks/log-tool.mjs",
    "src/legacyOrders.ts",
    "src/OrderProcessor.ts",
    "src/RefundHandler.ts",
    "src/Checkout.ts",
    "src/OrderProcessor.test.tsx",
    "src/RefundHandler.test.tsx",
    "utils/index.ts",
    "package.json",
    "tsconfig.json",
)


def repository_root() -> Path:
    return Path(__file__).resolve().parents[2]


def sports_shop_root() -> Path:
    return repository_root() / "sports-shop"


def tool_log_path(root: Path | None = None) -> Path:
    shop = root or sports_shop_root()
    return shop.parent / "tool-log.txt"


def list_fixture_files(root: Path | None = None) -> tuple[str, ...]:
    shop = root or sports_shop_root()
    found: list[str] = []
    for path in shop.rglob("*"):
        if path.is_file():
            found.append(path.relative_to(shop).as_posix())
    return tuple(sorted(found))


def validate_fixture(root: Path | None = None) -> FixtureValidation:
    shop = root or sports_shop_root()
    errors: list[str] = []
    present = set(list_fixture_files(shop))
    expected = set(EXPECTED_FILES)
    missing = tuple(sorted(expected - present))
    extras = tuple(sorted(present - expected))

    if missing:
        errors.append(f"Missing expected files: {', '.join(missing)}")
    if extras:
        errors.append(f"Unexpected extra files: {', '.join(extras)}")
    if len(present) != 11 and not missing and not extras:
        errors.append(f"Expected exactly 11 files, found {len(present)}.")

    settings_path = shop / ".claude" / "settings.json"
    if settings_path.exists():
        settings = json.loads(settings_path.read_text(encoding="utf-8"))
        deny = settings.get("permissions", {}).get("deny", [])
        if "Bash" not in deny:
            errors.append("settings.json must deny Bash.")
        hooks = settings.get("hooks", {}).get("PreToolUse", [])
        if not hooks:
            errors.append("settings.json must register a PreToolUse hook.")
    else:
        errors.append("Missing .claude/settings.json")

    hook = shop / ".claude" / "hooks" / "log-tool.mjs"
    if not hook.exists():
        errors.append("Missing .claude/hooks/log-tool.mjs")

    checkout = shop / "src" / "Checkout.ts"
    if checkout.exists() and "processLegacyOrder" in checkout.read_text(encoding="utf-8"):
        errors.append("Checkout.ts must not contain processLegacyOrder text.")

    barrel = shop / "utils" / "index.ts"
    if barrel.exists():
        text = barrel.read_text(encoding="utf-8")
        if "submitLegacyOrder" not in text or "processLegacyOrder" not in text:
            errors.append("utils/index.ts must re-export processLegacyOrder as submitLegacyOrder.")

    refund = shop / "src" / "RefundHandler.ts"
    if refund.exists():
        count = refund.read_text(encoding="utf-8").count("processLegacyOrder(orderId)")
        if count != 3:
            errors.append(
                f"RefundHandler.ts must contain processLegacyOrder(orderId) three times, found {count}."
            )

    for test_name in ("OrderProcessor.test.tsx", "RefundHandler.test.tsx"):
        test_path = shop / "src" / test_name
        if test_path.exists() and "processLegacyOrder" in test_path.read_text(encoding="utf-8"):
            errors.append(f"{test_name} must not contain processLegacyOrder.")

    return FixtureValidation(
        root=str(shop),
        ok=not errors,
        expected_files=EXPECTED_FILES,
        missing_files=missing,
        errors=tuple(errors),
    )
