#!/usr/bin/env python3
"""Check reported display consistency, never visual quality. Stdlib only.

Exit 0: consistent reported values; 1: contradiction/error; 2: incomplete evidence
or invalid input. Warnings do not certify presentation acceptance.
"""

import argparse
import json
import math
from pathlib import Path


def positive_number(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value > 0)


def dimensions(value):
    return (isinstance(value, list) and len(value) == 2
            and all(positive_number(n) for n in value))


def pixel_dimensions(value):
    return dimensions(value) and all(int(n) == n for n in value)


def audit(record, minimum=None):
    failures, incomplete, warnings = [], [], []
    result = {
        "scope": "reported display consistency only",
        "visualAcceptance": "not assessed",
        "failures": failures,
        "incomplete": incomplete,
        "warnings": warnings,
    }
    if not isinstance(record, dict):
        incomplete.append("Input must be a JSON object.")
    else:
        for key in ("viewport", "drawingBuffer"):
            if key not in record:
                incomplete.append(f"Missing {key}.")
            elif not dimensions(record[key]):
                failures.append(f"{key} must contain two positive finite dimensions.")
            elif key == "drawingBuffer" and not pixel_dimensions(record[key]):
                failures.append("drawingBuffer must contain integer pixel dimensions.")
        for key in ("pixelRatio", "nativePixelRatio"):
            if key not in record:
                incomplete.append(f"Missing {key}.")
            elif not positive_number(record[key]):
                failures.append(f"{key} must be positive and finite.")
        for key in ("ready", "benchmark"):
            if key not in record:
                incomplete.append(f"Missing {key}.")
            elif not isinstance(record[key], bool):
                failures.append(f"{key} must be boolean.")
        if record.get("ready") is False:
            failures.append("Scene is not ready.")
        if record.get("benchmark") is True:
            warnings.append("Benchmark mode: recheck the normal product entry.")
        if "errors" not in record:
            incomplete.append("Missing errors list.")
        elif not isinstance(record["errors"], list):
            failures.append("errors must be a list.")
        elif record["errors"]:
            failures.append(f"Runtime reports {len(record['errors'])} error(s).")
        if "postProcessingBuffer" not in record:
            incomplete.append("Missing postProcessingBuffer; use null for no stage.")
        elif record["postProcessingBuffer"] is not None:
            if not pixel_dimensions(record["postProcessingBuffer"]):
                failures.append("postProcessingBuffer must be integer pixel dimensions or null.")

        viewport = record.get("viewport")
        ratio = record.get("pixelRatio")
        native = record.get("nativePixelRatio")
        if dimensions(viewport) and positive_number(ratio):
            expected = [n * ratio for n in viewport]
            if not all(math.isfinite(n) for n in expected):
                failures.append("Expected pixel dimensions exceed numeric range.")
            else:
                result["expectedFullResolution"] = expected
                for key in ("drawingBuffer", "postProcessingBuffer"):
                    actual = record.get(key)
                    if dimensions(actual) and any(abs(a - b) > 1 for a, b in zip(actual, expected)):
                        failures.append(f"{key} does not match viewport × pixelRatio (±1 px).")
        if positive_number(ratio):
            if minimum is not None and ratio < minimum:
                failures.append("Effective pixelRatio is below the declared quality floor.")
            if positive_number(native) and ratio < native:
                warnings.append("Below native pixel ratio; verify the approved cap and visible clarity.")

    result["status"] = "failed" if failures else "incomplete" if incomplete else "consistent"
    return result, 1 if failures else 2 if incomplete else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--min-pixel-ratio", type=float, help="Only use the agreed SPEC floor.")
    args = parser.parse_args()
    if args.min_pixel_ratio is not None and not positive_number(args.min_pixel_ratio):
        parser.error("--min-pixel-ratio must be positive and finite")
    try:
        record = json.loads(args.record.read_text(encoding="utf-8"))
        result, code = audit(record, args.min_pixel_ratio)
    except (OSError, UnicodeError, ValueError, OverflowError) as error:
        result, code = {
            "status": "invalid-input", "visualAcceptance": "not assessed",
            "error": str(error),
        }, 2
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    raise SystemExit(code)


if __name__ == "__main__":
    main()
