import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack

class Lsquic(Stack):
    NAME = "lsquic"

    # Mapping internal names to lsquic numeric flags
    CUBIC = "1"
    BBR = "2"
    ADAPTIVE = "3"  

    def __init__(self, server_ip, server_hostname, server_pw_path,
                 server_path, client_path, server_cert_path, server_key_path):
        self.server_ip = server_ip
        self.server_hostname = server_hostname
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
        # Format: -c domain,cert,key
        cert_spec = f"{self.server_ip},{self.cert_path},{self.key_path}"
        
        return [
            "timeout", str(duration_s + 20),
            self.server_path,
            "-s", f"0.0.0.0:{port_no}",
            "-c", cert_spec,
            "-A", cc_algo,
            "-r", "/home/aarush"  # Document root, adjust if you need a specific folder
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        return [
            "timeout", str(duration_s + 20),
            self.client_path,
            "-s", f"{self.server_ip}:{port_no}",
            "-H", self.server_ip,
            "-p", "/index.html",
            "-A", cc_algo
        ]

    @staticmethod
    def get_cc_algos():
        # Return the mapped values used by lsquic flags
        return [Lsquic.CUBIC, Lsquic.BBR , Lsquic.ADAPTIVE]