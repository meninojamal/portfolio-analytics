"""Summarize synthetic feedback responses by month and channel."""

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class Response:
    month: str
    channel: str
    score: int


def load_responses(path: Path) -> list[Response]:
    responses = []
    with path.open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        required = {"date", "channel", "score"}
        missing = required.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

        for line_number, row in enumerate(reader, start=2):
            try:
                date = datetime.strptime((row.get("date") or "").strip(), "%Y-%m-%d")
            except ValueError as exc:
                raise ValueError(f"Invalid date on line {line_number}") from exc

            channel = (row.get("channel") or "").strip().lower()
            if not channel:
                raise ValueError(f"Missing channel on line {line_number}")

            try:
                score = int((row.get("score") or "").strip())
            except ValueError as exc:
                raise ValueError(f"Invalid score on line {line_number}") from exc
            if not 0 <= score <= 10:
                raise ValueError(f"Score out of range on line {line_number}: expected 0-10")

            responses.append(Response(date.strftime("%Y-%m"), channel, score))

    if not responses:
        raise ValueError("The input file contains no responses")
    return responses


def summarize_group(scores: list[int]) -> dict[str, int | float]:
    if not scores:
        raise ValueError("Cannot summarize an empty group")

    promoters = sum(score >= 9 for score in scores)
    detractors = sum(score <= 6 for score in scores)
    total = len(scores)
    return {
        "responses": total,
        "average_score": round(sum(scores) / total, 2),
        "promoters_percent": round(promoters * 100 / total, 1),
        "detractors_percent": round(detractors * 100 / total, 1),
        "nps": round((promoters - detractors) * 100 / total, 1),
    }


def summarize(responses: list[Response]) -> dict[str, object]:
    by_month: dict[str, list[int]] = defaultdict(list)
    by_channel: dict[str, list[int]] = defaultdict(list)
    for response in responses:
        by_month[response.month].append(response.score)
        by_channel[response.channel].append(response.score)

    return {
        "overall": summarize_group([response.score for response in responses]),
        "by_month": {
            key: summarize_group(by_month[key]) for key in sorted(by_month)
        },
        "by_channel": {
            key: summarize_group(by_channel[key]) for key in sorted(by_channel)
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Synthetic feedback CSV")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("build") / "feedback_summary.json",
        help="Output JSON path (default: build/feedback_summary.json)",
    )
    args = parser.parse_args()

    try:
        report = summarize(load_responses(args.input))
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
