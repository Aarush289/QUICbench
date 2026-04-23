import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack


class Aioquic(Stack):
    NAME = "aioquic"

    # Supported CC algorithms in aioquic
    CUBIC = "cubic"
    RENO = "reno"

    def __init__(self, server_ip, server_hostname, server_pw_path,
                 server_path, client_path):
        self.server_ip = server_ip
        self.server_hostname = server_hostname
        self.server_path = server_path   # path to http3_server.py
        self.client_path = client_path   # path to http3_client.py

    def run_remote_server(self, port_no, cc_algo, duration_s):
        cmd = self.run_server_cmd(port_no, cc_algo, duration_s)
        cmd = get_remote_cmd(self.server_hostname, cmd)
        return subprocess.Popen(cmd)

    def run_client(self, port_no, cc_algo, duration_s):
        cmd = self.run_client_cmd(port_no, cc_algo, duration_s)
        return subprocess.Popen(cmd)

    def run_server_cmd(self, port_no, cc_algo, duration_s):
        return [
            "timeout", str(duration_s + 60),
            "python3", self.server_path,
            "--certificate", "cert.pem",
            "--private-key", "key.pem",
            "--port", str(port_no),
            "--root", "htdocs",
            "--congestion-control-algorithm", cc_algo
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        return [
            "timeout", str(duration_s + 60),
            "python3", self.client_path,
            "--insecure",
            f"https://{self.server_ip}:{port_no}/index.html",
            "--output-dir", "."
        ]

    @staticmethod
    def get_cc_algos():
        return [Aioquic.CUBIC, Aioquic.RENO]