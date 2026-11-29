import json

MIN_BYTES = 2 * 1024 * 1024
MIN_BITS_PER_SECOND = 20_000_000


def parser(text):
    result = {
        "passed": False,
        "bits_per_second": None,
        "bytes": None,
        "seconds": None,
        "error": None,
    }
    text = (text or "").strip()
    if not text:
        result["error"] = "iperf3 produced no output"
        return result
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        result["error"] = text
        return result
    if data.get("error"):
        result["error"] = data["error"]
        return result
    try:
        summary = data["end"]["sum_sent"]
    except (KeyError, TypeError):
        result["error"] = "iperf3 JSON has no sender summary"
        return result
    result["bits_per_second"] = summary["bits_per_second"]
    result["bytes"] = summary["bytes"]
    result["seconds"] = summary["seconds"]
    if summary["bytes"] <= MIN_BYTES:
        result["error"] = f"transfer {summary['bytes']} bytes is not above 2 MB"
        return result
    if summary["bits_per_second"] <= MIN_BITS_PER_SECOND:
        result["error"] = (
            f"bitrate {summary['bits_per_second']:.0f} bit/s is not above 20 Mbit/s"
        )
        return result
    result["passed"] = True
    return result
