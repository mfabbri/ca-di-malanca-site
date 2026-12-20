"""Compare supplied editorial timing observations offline."""
from statistics import median
import re

from .client import ClientError


def compare_editorial_times(data):
    try:
        if not isinstance(data, dict) or set(data) != {"task_id", "manual", "assisted"}:
            raise ValueError()
        if not isinstance(data["task_id"], str) or not data["task_id"].strip():
            raise ValueError()
        samples, paired = {}, {}
        paired_mode = None
        for mode in ("manual", "assisted"):
            rows = data[mode]
            if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
                raise ValueError()
            seconds = []
            by_id = {}
            for row in rows:
                if (not isinstance(row, dict) or set(row) not in ({"seconds", "quality_reviewed"},
                                                                  {"seconds", "quality_reviewed", "sample_id"})
                        or type(row["seconds"]) not in (int, float) or not 0 < row["seconds"] <= 1e9
                        or row["quality_reviewed"] is not True):
                    raise ValueError()
                has_id = "sample_id" in row
                if paired_mode is None:
                    paired_mode = has_id
                if has_id != paired_mode:
                    raise ValueError()
                if has_id:
                    key = row["sample_id"]
                    if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", key) or key in by_id:
                        raise ValueError()
                    by_id[key] = row["seconds"]
                seconds.append(row["seconds"])
            paired[mode] = by_id
            samples[mode] = {"count": len(seconds), "median_seconds": median(seconds),
                             "range_seconds": [min(seconds), max(seconds)]}
        manual, assisted = (samples[k]["median_seconds"] for k in ("manual", "assisted"))
        if paired_mode and set(paired["manual"]) != set(paired["assisted"]):
            raise ValueError()
        result = {"samples": samples, "time_saved_seconds": manual - assisted,
                "time_saved_percent": 100 * (manual - assisted) / manual,
                "interpretation": "descriptive_only"}
        if paired_mode:
            savings = [paired["manual"][key] - paired["assisted"][key] for key in paired["manual"]]
            result["paired"] = {"count": len(paired["manual"]),
                                "median_saved_seconds": median(savings)}
            result["paired_distribution"] = {
                "faster": sum(value > 0 for value in savings),
                "unchanged": sum(value == 0 for value in savings),
                "slower": sum(value < 0 for value in savings),
                "range_saved_seconds": [min(savings), max(savings)]}
        return result
    except (ValueError, KeyError, TypeError, OverflowError):
        raise ClientError("Misure editoriali mancanti o non revisionate.") from None


def compare_editorial_study(data):
    """Summarize distinct tasks without treating different tasks as paired samples."""
    if not isinstance(data, dict) or set(data) != {"tasks"} or not isinstance(data["tasks"], list):
        raise ClientError("Studio editoriale non valido.")
    if not 1 <= len(data["tasks"]) <= 100:
        raise ClientError("Numero di attività non valido.")
    reports = {}
    for task in data["tasks"]:
        report = compare_editorial_times(task)
        key = task["task_id"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", key) or key in reports:
            raise ClientError("Identità delle attività assenti o duplicate.")
        reports[key] = report
    manual = sum(r["samples"]["manual"]["median_seconds"] for r in reports.values())
    assisted = sum(r["samples"]["assisted"]["median_seconds"] for r in reports.values())
    return {"tasks": reports, "sum_of_task_medians_seconds": {"manual": manual, "assisted": assisted},
            "difference_seconds": manual - assisted, "interpretation": "descriptive_only"}
