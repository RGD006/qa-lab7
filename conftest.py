from pathlib import Path

import paramiko
import pytest

SSH_USER = "vboxuser"
SSH_PASSWORD = "1111"
SERVER_HOST = "192.168.0.68"
CLIENT_HOST = "192.168.0.76"
REMOTE_DIR = "/tmp/qa-lab7"
SCRIPT_NAMES = ("start_iperf_server.sh", "run_iperf_client.sh")
SCRIPTS = Path(__file__).resolve().parent / "scripts"


def connect(host):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        host,
        username=SSH_USER,
        password=SSH_PASSWORD,
        timeout=15,
        banner_timeout=15,
        auth_timeout=15,
        look_for_keys=False,
        allow_agent=False,
    )
    return client


def run(ssh, command):
    _stdin, stdout, stderr = ssh.exec_command(command)
    out = stdout.read().decode()
    err = stderr.read().decode()
    code = stdout.channel.recv_exit_status()
    return code, out, err


def upload_scripts(ssh):
    sftp = ssh.open_sftp()
    try:
        try:
            sftp.mkdir(REMOTE_DIR)
        except OSError:
            pass
        for name in SCRIPT_NAMES:
            remote = f"{REMOTE_DIR}/{name}"
            sftp.put(str(SCRIPTS / name), remote)
            sftp.chmod(remote, 0o755)
    finally:
        sftp.close()


def sudo(ssh, command):
    return run(ssh, f"echo {SSH_PASSWORD} | sudo -S -p '' {command}")


def remove_scripts(ssh):
    run(ssh, "pkill -u \"$(id -un)\" -x iperf3 >/dev/null 2>&1 || true; rm -rf /tmp/qa-lab7")


@pytest.fixture
def iperf_hosts():
    server = connect(SERVER_HOST)
    client = None
    stopped_service = False
    try:
        client = connect(CLIENT_HOST)
        upload_scripts(server)
        upload_scripts(client)
        code, out, err = sudo(server, "systemctl stop iperf3")
        if code != 0:
            detail = (err or out).strip() or f"exit {code}"
            raise RuntimeError(f"could not stop iperf3.service on {SERVER_HOST}: {detail}")
        stopped_service = True
        code, out, err = run(server, f"{REMOTE_DIR}/start_iperf_server.sh")
        if code != 0:
            detail = (err or out).strip() or f"exit {code}"
            raise RuntimeError(f"iperf3 server did not start on {SERVER_HOST}: {detail}")
        yield client
    finally:
        try:
            remove_scripts(server)
            if stopped_service:
                sudo(server, "systemctl start iperf3")
        finally:
            server.close()
        if client is not None:
            try:
                remove_scripts(client)
            finally:
                client.close()
