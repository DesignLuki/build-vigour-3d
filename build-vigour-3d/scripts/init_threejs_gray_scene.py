#!/usr/bin/env python3
"""Create an isolated Three.js gray-model review workspace from the bundled template."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_ROOT = SKILL_ROOT / "assets" / "threejs-gray-scene"
PLAN_TARGET = Path("public/scene-plan.example.json")


def validate_plan(path: Path) -> None:
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read scene plan {path}: {exc}") from exc

    required = {
        "schemaVersion",
        "projectId",
        "revision",
        "status",
        "units",
        "upAxis",
        "site",
        "camera",
        "lighting",
        "objects",
    }
    missing = sorted(required.difference(plan)) if isinstance(plan, dict) else sorted(required)
    if missing:
        raise SystemExit(f"Scene plan is missing required keys: {', '.join(missing)}")
    if plan.get("schemaVersion") != 1 or plan.get("units") != "m" or plan.get("upAxis") != "Z":
        raise SystemExit("The template requires scene-plan schemaVersion 1, metres, and Z-up")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Copy the bundled Vite + Three.js gray-model editor into a new directory."
    )
    parser.add_argument("output", type=Path, help="New workspace directory; it must not already exist")
    parser.add_argument(
        "--plan",
        type=Path,
        help="Optional schemaVersion 1 scene-plan JSON to install as the initial plan",
    )
    parser.add_argument("--editor-config", type=Path, help="Optional explicit editable roots, groups, and path bindings JSON")
    args = parser.parse_args()

    output = args.output.expanduser().resolve()
    if output.exists():
        raise SystemExit(f"Refusing to overwrite existing path: {output}")
    if not TEMPLATE_ROOT.is_dir():
        raise SystemExit(f"Bundled template is missing: {TEMPLATE_ROOT}")

    plan_path = args.plan.expanduser().resolve() if args.plan else None
    if plan_path:
        validate_plan(plan_path)

    config_path = args.editor_config.expanduser().resolve() if args.editor_config else None
    if config_path:
        json.loads(config_path.read_text(encoding="utf-8"))
    shutil.copytree(TEMPLATE_ROOT, output, ignore=shutil.ignore_patterns("node_modules", "dist", "review-state", "evidence", "__pycache__"))
    if plan_path:
        shutil.copy2(plan_path, output / PLAN_TARGET)
    if config_path:
        shutil.copy2(config_path, output / "public/editor-config.json")
    else:
        (output / "public/editor-config.json").write_text("null\n", encoding="utf-8")

    print(f"Created gray-model workspace: {output}")
    print("Next: npm install && npm run dev")
    print(f"Initial plan: {output / PLAN_TARGET}")


if __name__ == "__main__":
    main()
