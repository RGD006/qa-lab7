#!/bin/sh
iperf3 -s -B 10.0.0.1 -D
sleep 0.5
pgrep -u "$(id -un)" -x iperf3 >/dev/null
