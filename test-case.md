# Test cases

Automated checks in `iperf_auto.py`. The script runs `iperf3 -c <address> -J -t 5 --connect-timeout 2000`, reads JSON from stdout, and takes the sender summary from `end.sum_sent`. A run passes when `bits_per_second` is at least 10000000. A connection error, a non-zero exit, or a bitrate under that limit is a fail. The process exits 0 only when the real server passes and the wrong address fails.

**Test 1.1** TCP throughput to the iperf3 server

**Test objective:** Verify that `client("192.168.0.68")` connects, `parser` reads the sender summary, and `report` prints PASS.

**Preconditions:** iperf3 3.18 is installed. An iperf3 server is listening on 192.168.0.68 port 5201. The client on this LAN is 192.168.0.54. `SERVER_IP` is 192.168.0.68. `MIN_BITS_PER_SECOND` is 10000000. `DURATION_SEC` is 5.

**Requirements:** FU-1. The JSON field `end.sum_sent.bits_per_second` must be at least 10000000. The console line for this test must start with PASS.

**Priority:** High

**Severity:** Major

**Tester:** Vladyslav Sukhomlin

**Result:** Passed.

| Steps | Expected result |
| --- | --- |
| `client` starts `iperf3 -c 192.168.0.68 -J -t 5 --connect-timeout 2000` and keeps stdout. | The process exits 0 and stdout is a JSON object with no `error` field. |
| `parser` reads `end.sum_sent`. | `bits_per_second`, `bytes` and `seconds` are filled in. `passed` is true. |
| `report` prints the sender summary. | The line is `PASS`, with the bitrate in Mbit/s, the byte count and the duration. |

**Test 1.2** TCP connect to the wrong server address

**Test objective:** Verify that `client("192.168.0.250")` does not produce a sender summary and `report` prints FAIL.

**Preconditions:** Test 1.1 can pass. No iperf3 server is listening on 192.168.0.250. `WRONG_IP` is 192.168.0.250. The connect timeout is 2000 ms.

**Requirements:** FU-1. A run to the wrong address must set `passed` to false and must not report a bitrate. The console line for this test must start with FAIL.

**Priority:** High

**Severity:** Major

**Tester:** Vladyslav Sukhomlin

**Result:** Failed, as required for this negative check.

| Steps | Expected result |
| --- | --- |
| `client` starts `iperf3 -c 192.168.0.250` with the same flags. | iperf3 does not open a test session. |
| `parser` reads the JSON. | The object contains `error`. `bits_per_second` stays empty. `passed` is false. |
| `report` prints the error text. | The line is `FAIL` and names the connect error. |
| `main` compares the two checks. | The real server passed and the wrong address failed, so the process exits 0 and prints `Result: the real server passed, the wrong address failed.` |

## Run evidence

`python3 iperf_auto.py` on 29 Nov 2026. Client 192.168.0.54, iperf3 3.18.

```
Run iperf3 -c 192.168.0.68
Test 1.1  TCP throughput to the iperf3 server
server: 192.168.0.68
PASS  6126.20 Mbit/s, 3831234560 bytes, 5.00 s

Run iperf3 -c 192.168.0.250
Test 1.2  TCP connect to the wrong server address
server: 192.168.0.250
FAIL  unable to connect to server - server may have stopped running or use a different port, firewall issue, etc.: Connection timed out

Result: the real server passed, the wrong address failed.
```
