import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack

class Quicly(Stack):
    NAME = "quicly"

    # Congestion Control Mappings
    CUBIC = "cubic"
    RENO = "reno"
    PICO = "pico"

    def __init__(self, server_ip, server_hostname, server_pw_path,
                 server_path, client_path, server_cert_path, server_key_path):
        self.server_ip = server_ip
        self.server_hostname = server_hostname
        # In quicly, these are often the same './cli' binary
        self.server_path = server_path 
        self.client_path = client_path
        self.cert_path = server_cert_path
        self.key_path = server_key_path

    def run_remote_server(self, port_no, cc_algo, duration_s):
        cmd = self.run_server_cmd(port_no, cc_algo, duration_s)
        cmd = get_remote_cmd(self.server_hostname, cmd)
        return subprocess.Popen(cmd)

    def run_client(self, port_no, cc_algo, duration_s):
        cmd = self.run_client_cmd(port_no, cc_algo, duration_s)
        return subprocess.Popen(cmd)

    def run_server_cmd(self, port_no, cc_algo, duration_s):
        return [
            "timeout", str(duration_s + 10),
            self.server_path,
            "-c", self.cert_path,
            "-k", self.key_path,
            "-C", cc_algo,
            "0.0.0.0", str(port_no)
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        return [
            "timeout", str(duration_s + 10),
            self.client_path,
            "-C", cc_algo,
            "-p", "/index.html",
            self.server_ip, str(port_no)
        ]

    @staticmethod
    def get_cc_algos():
        return [Quicly.CUBIC, Quicly.RENO , Quicly.PICO]