from parser import MIN_BITS_PER_SECOND, MIN_BYTES, parser

REMOTE_DIR = "/tmp/qa-lab7"
WRONG_IP = "10.0.0.250"


def run(ssh, command):
    _stdin, stdout, stderr = ssh.exec_command(command)
    out = stdout.read().decode()
    err = stderr.read().decode()
    code = stdout.channel.recv_exit_status()
    return code, out, err


def test_iperf3_between_vms(iperf_hosts):
    code, out, err = run(iperf_hosts, f"{REMOTE_DIR}/run_iperf_client.sh")
    parsed = parser(out)
    assert err.strip() == ""
    assert code == 0
    assert parsed["error"] is None, parsed["error"]
    assert parsed["bytes"] > MIN_BYTES
    assert parsed["bits_per_second"] > MIN_BITS_PER_SECOND
    megabits = parsed["bits_per_second"] / 1_000_000
    print(
        f"PASS  {megabits:.2f} Mbit/s, {parsed['bytes']} bytes, {parsed['seconds']:.2f} s"
    )


def test_iperf3_wrong_address(iperf_hosts):
    code, out, err = run(
        iperf_hosts,
        f"iperf3 -c {WRONG_IP} -t 5 -J --connect-timeout 2000",
    )
    parsed = parser(out or err)
    assert code != 0
    assert parsed["passed"] is False
    assert parsed["bits_per_second"] is None
    assert parsed["error"]
    print(f"FAIL  {parsed['error']}")
