import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack


class Xquic(Stack):
    NAME = "xquic"

    RENO = "r"
    CUBIC = "c"
    BBR = "b"

    def __init__(self, server_ip, server_hostname, server_pw_path,
                 server_path, client_path):
        self.server_ip = server_ip
        self.server_hostname = server_hostname
        self.server_path = server_path
        self.client_path = client_path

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
            self.server_path,
            "-a", "0.0.0.0",
            "-p", str(port_no),
            "-c", cc_algo,      # r / b / c
            "-l", "d"           # debug logs (optional but useful)
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        return [
            "timeout", str(duration_s + 60),
            self.client_path,
            "-a", self.server_ip,
            "-p", str(port_no),
            "-u", "https://localhost/index.html",
            "-G",                # GET request
            "-c", cc_algo        # keep CC consistent with server
        ]

    @staticmethod
    def get_cc_algos():
        return [Xquic.RENO, Xquic.CUBIC, Xquic.BBR]