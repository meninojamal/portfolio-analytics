"""Report simple quality issues in a CSV file."""

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path


REQUIRED_COLUMNS = {"record_id", "date", "channel", "score"}


def inspect_csv(path: Path) -> dict[str, object]:
    issues = []
    seen_ids = set()
    row_count = 0

    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing_columns = REQUIRED_COLUMNS.difference(reader.fieldnames or [])
        if missing_columns:
            raise ValueError(
                f"Missing required columns: {', '.join(sorted(missing_columns))}"
            )

        for line_number, row in enumerate(reader, start=2):
            row_count += 1
            record_id = (row.get("record_id") or "").strip()
            if not record_id:
                issues.append({"line": line_number, "code": "missing_id"})
            elif record_id in seen_ids:
                issues.append({"line": line_number, "code": "duplicate_id"})
            else:
                seen_ids.add(record_id)

            if not (row.get("channel") or "").strip():
                issues.append({"line": line_number, "code": "missing_channel"})

            try:
                datetime.strptime((row.get("date") or "").strip(), "%Y-%m-%d")
            except ValueError:
                issues.append({"line": line_number, "code": "invalid_date"})

            try:
                score = int((row.get("score") or "").strip())
            except ValueError:
                issues.append({"line": line_number, "code": "invalid_score"})
            else:
                if not 0 <= score <= 10:
                    issues.append({"line": line_number, "code": "score_out_of_range"})

    return {
        "rows_checked": row_count,
        "issue_count": len(issues),
        "issues": issues,
        "valid": not issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV file to inspect")
    args = parser.parse_args()

    try:
        report = inspect_csv(args.input)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))

    print(json.dumps(report, indent=2))
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
