# Test cases

**Test 1.1** TCP throughput to the iperf3 server

**Test objective:** Verify that the client connects to the iperf3 server and the sender bitrate stays at or above 10 Mbit/s.

**Preconditions:** iperf3 3.18 is installed on the client. The iperf3 server is listening on 192.168.0.68 port 5201. The client address on this LAN is 192.168.0.54. The tester can run `iperf3 -c 192.168.0.68`.

**Requirements:** FU-1. A TCP iperf3 run to 192.168.0.68 must finish, and `end.sum_sent.bits_per_second` must be at least 10000000.

**Priority:** High

**Severity:** Major

**Tester:** Vladyslav Sukhomlin

**Result:** Passed. See the console run of `legacy/iperf_auto.py`.

| Steps | Expected result |
| --- | --- |
| Start an iperf3 client against 192.168.0.68 for 5 seconds. | The client connects to port 5201. |
| Read the sender summary. | The sender bitrate is at least 10 Mbit/s. |

**Test 1.2** TCP connect to the wrong server address

**Test objective:** Verify that the same check fails when the client is pointed at an address that is not the iperf3 server.

**Preconditions:** Test 1.1 can pass against 192.168.0.68. No iperf3 server is listening on 192.168.0.250. The client connect timeout is 2 seconds.

**Requirements:** FU-1. A run aimed at the wrong address must not report a bitrate. The check result is fail.

**Priority:** High

**Severity:** Major

**Tester:** Vladyslav Sukhomlin

**Result:** Failed, as required for this negative check.

| Steps | Expected result |
| --- | --- |
| Start an iperf3 client against 192.168.0.250. | The client does not open a test session. |
| Read the client error. | The message says the client could not connect to the server. No sender bitrate is produced. |

## Run evidence

`python3 legacy/iperf_auto.py` on 29 Nov 2026. Client 192.168.0.54, iperf3 3.18.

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
