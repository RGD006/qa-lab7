import json
import subprocess

SERVER_IP = "192.168.0.68"
WRONG_IP = "192.168.0.250"
MIN_BITS_PER_SECOND = 10_000_000
DURATION_SEC = "5"


def client(server_ip):
    print(f"Run iperf3 -c {server_ip}")
    return subprocess.run(
        [
            "iperf3",
            "-c",
            server_ip,
            "-J",
            "-t",
            DURATION_SEC,
            "--connect-timeout",
            "2000",
        ],
        capture_output=True,
        text=True,
    )


def parser(completed):
    result = {
        "passed": False,
        "bits_per_second": None,
        "bytes": None,
        "seconds": None,
        "error": None,
    }
    text = (completed.stdout or "").strip()
    if not text:
        result["error"] = (completed.stderr or "").strip() or "iperf3 produced no output"
        return result
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        result["error"] = text
        return result
    if data.get("error") or completed.returncode != 0:
        result["error"] = data.get("error") or (completed.stderr or "").strip() or "iperf3 failed"
        return result
    summary = data["end"]["sum_sent"]
    result["bits_per_second"] = summary["bits_per_second"]
    result["bytes"] = summary["bytes"]
    result["seconds"] = summary["seconds"]
    if summary["bits_per_second"] < MIN_BITS_PER_SECOND:
        result["error"] = (
            f"bitrate {summary['bits_per_second']:.0f} bit/s is below {MIN_BITS_PER_SECOND} bit/s"
        )
        return result
    result["passed"] = True
    return result


def report(title, server_ip, result):
    print(title)
    print(f"server: {server_ip}")
    if result["passed"]:
        megabits = result["bits_per_second"] / 1_000_000
        print(
            f"PASS  {megabits:.2f} Mbit/s, {result['bytes']} bytes, {result['seconds']:.2f} s"
        )
    else:
        print(f"FAIL  {result['error']}")
    print()
    return result["passed"]


def main():
    good = parser(client(SERVER_IP))
    good_passed = report("Test 1.1  TCP throughput to the iperf3 server", SERVER_IP, good)
    bad = parser(client(WRONG_IP))
    bad_failed = not report("Test 1.2  TCP connect to the wrong server address", WRONG_IP, bad)
    if good_passed and bad_failed:
        print("Result: the real server passed, the wrong address failed.")
        return 0
    print("Result: the two checks did not come out as expected.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
