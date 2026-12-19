"""Compare supplied editorial timing observations offline."""
from statistics import median

from .client import ClientError


def compare_editorial_times(data):
    try:
        if not isinstance(data, dict) or set(data) != {"task_id", "manual", "assisted"}:
            raise ValueError()
        if not isinstance(data["task_id"], str) or not data["task_id"].strip():
            raise ValueError()
        samples = {}
        for mode in ("manual", "assisted"):
            rows = data[mode]
            if not isinstance(rows, list) or not 1 <= len(rows) <= 100:
                raise ValueError()
            seconds = []
            for row in rows:
                if (not isinstance(row, dict) or set(row) != {"seconds", "quality_reviewed"}
                        or type(row["seconds"]) not in (int, float) or not 0 < row["seconds"] <= 1e9
                        or row["quality_reviewed"] is not True):
                    raise ValueError()
                seconds.append(row["seconds"])
            samples[mode] = {"count": len(seconds), "median_seconds": median(seconds),
                             "range_seconds": [min(seconds), max(seconds)]}
        manual, assisted = (samples[k]["median_seconds"] for k in ("manual", "assisted"))
        return {"samples": samples, "time_saved_seconds": manual - assisted,
                "time_saved_percent": 100 * (manual - assisted) / manual,
                "interpretation": "descriptive_only"}
    except (ValueError, KeyError, TypeError, OverflowError):
        raise ClientError("Misure editoriali mancanti o non revisionate.") from None
