import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack

class QuicGo(Stack):
    NAME = "quicgo"

    # Internal labels for CCAs
    RENO = "reno"
    CUBIC = "cubic"

    def __init__(self, server_ip, server_hostname, server_pw_path,
                 server_path, client_path, server_cert_path, server_key_path):
        self.server_ip = server_ip
        self.server_hostname = server_hostname
        self.server_path = server_path
        self.client_path = client_path
        self.cert_path = server_cert_path
        self.key_path = server_key_path
        self.www_dir = "/home/aarush/" # Path where index.html lives (prevents 404)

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
            "-bind", f"0.0.0.0:{port_no}",
            "-cert", self.cert_path,
            "-key", self.key_path,
            "-www", self.www_dir,
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        # The quic-go example client expects the URL as a positional argument
        return [
            "timeout", str(duration_s + 60),
            self.client_path,
            "-insecure",
            f"https://{self.server_ip}:{port_no}/index.html"
        ]

    @staticmethod
    def get_cc_algos():
        return [QuicGo.RENO,QuicGo.CUBIC]
    
# BY DEFAULT QuicGo is using RENO and to make it use cubic , go to /internal/ackhandler/send_packet_handler.go and look for "NewCubicSender" and change the flag 