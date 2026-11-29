#!/bin/sh
exec iperf3 -c 10.0.0.1 -t 5 -J --connect-timeout 2000
