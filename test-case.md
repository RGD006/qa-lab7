# Test cases

Automated checks in `test_iperf.py`. The fixture `iperf_hosts` in `conftest.py` opens SSH as `vboxuser` to the server `192.168.0.68` and the client `192.168.0.76`, and copies `scripts/start_iperf_server.sh` and `scripts/run_iperf_client.sh` to `/tmp/qa-lab7/` on both machines. It stops `iperf3.service` on the server, then runs `iperf3 -s -B 10.0.0.1 -D` so the measurement uses the `10.0.0.0/24` link. `parser.py` reads the sender summary from the iperf3 JSON field `end.sum_sent`. A run passes when `bytes` is above 2097152 and `bits_per_second` is above 20000000. The code after `yield` stops the iperf3 process started for the test, deletes `/tmp/qa-lab7`, starts `iperf3.service` again, and closes both SSH sessions.

**Test 2.1** TCP throughput between the virtual machines

**Test objective:** Verify that `test_iperf3_between_vms` runs the uploaded client script on `10.0.0.10` against `10.0.0.1`, and `parser` accepts the sender summary.

**Preconditions:** iperf3 is installed on both virtual machines. The server inside address is `10.0.0.1` and its bridged address is `192.168.0.68`. The client inside address is `10.0.0.10` and its bridged address is `192.168.0.76`. SSH to both machines accepts `vboxuser`. `iperf3.service` may already be listening on port 5201. `MIN_BYTES` is 2097152. `MIN_BITS_PER_SECOND` is 20000000. The client script runs for 5 seconds.

**Requirements:** FU-1. `end.sum_sent.bytes` must be above 2097152 and `end.sum_sent.bits_per_second` must be above 20000000. The client script stderr is empty and its exit code is 0.

**Priority:** High

**Severity:** Major

**Tester:** Vladyslav Sukhomlin

**Result:** Passed. 4858.42 Mbit/s, 3038248960 bytes, 5.00 s.

| Steps | Expected result |
| --- | --- |
| `iperf_hosts` copies both scripts to `/tmp/qa-lab7/`, stops `iperf3.service`, and runs `start_iperf_server.sh`. | iperf3 listens on `10.0.0.1` port 5201. |
| The test runs `/tmp/qa-lab7/run_iperf_client.sh` on `192.168.0.76`. | The client on `10.0.0.10` finishes a 5 second JSON run to `10.0.0.1`. stderr is empty and the exit code is 0. |
| `parser` reads `end.sum_sent`. | `bytes` is above 2097152, `bits_per_second` is above 20000000, and `passed` is true. |
| The code after `yield` runs. | The test iperf3 process is stopped, `/tmp/qa-lab7` is removed, `iperf3.service` is started, and both SSH sessions are closed. |

**Test 2.2** TCP connect to the wrong address on 10.0.0.0/24

**Test objective:** Verify that the same client virtual machine fails to open a test session when the address is `10.0.0.250`.

**Preconditions:** Test 2.1 can pass. No iperf3 server is listening on `10.0.0.250`. The connect timeout is 2000 ms. The fixture runs again for this test.

**Requirements:** FU-1. A run aimed at `10.0.0.250` must set `passed` to false and must not report a bitrate. pytest reports this test as PASSED because that failure is the expected result.

**Priority:** High

**Severity:** Major

**Tester:** Vladyslav Sukhomlin

**Result:** The client failed to connect, as required for this negative check. pytest result: PASSED.

| Steps | Expected result |
| --- | --- |
| `iperf_hosts` prepares both machines again. | Scripts are on both hosts and iperf3 is listening on `10.0.0.1`. |
| The test runs `iperf3 -c 10.0.0.250 -t 5 -J --connect-timeout 2000` on `192.168.0.76`. | iperf3 does not open a test session. The exit code is not 0. |
| `parser` reads the JSON. | The object contains `error`. `bits_per_second` stays empty. `passed` is false. |
| The code after `yield` runs. | Scripts are removed, `iperf3.service` is running, and both SSH sessions are closed. |

## Run evidence

`./venv/bin/pytest test_iperf.py -v -s` on 29 Nov 2026. pytest 9.2.0. The client script ran on `192.168.0.76` (`10.0.0.10`) against `10.0.0.1`.

```
============================= test session starts ==============================
platform linux -- Python 3.13.3, pytest-9.2.0, pluggy-1.7.0 -- /home/rgd006/projects/qa/lab7/venv/bin/python
cachedir: .pytest_cache
rootdir: /home/rgd006/projects/qa/lab7
collecting ... collected 2 items

test_iperf.py::test_iperf3_between_vms PASS  4858.42 Mbit/s, 3038248960 bytes, 5.00 s
PASSED
test_iperf.py::test_iperf3_wrong_address FAIL  unable to connect to server - server may have stopped running or use a different port, firewall issue, etc.: Connection timed out
PASSED

============================== 2 passed in 8.47s ===============================
```
