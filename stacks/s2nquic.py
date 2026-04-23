import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack

class S2NQuic(Stack):
    NAME = "s2nquic"

    # s2n-quic defaults to bbr, CUBIC is supported but usually 
    # requires a custom provider in the source code.
    CUBIC = "cubic"  # go to s2n-quic/quic/s2n-quic-qns/src/congestion_control.rs and update it 
    BBR = "bbr"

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
        # s2n-quic echo server takes positional arguments: [LISTEN_ADDR] [CERT] [KEY]
        return [
            "timeout", str(duration_s + 60),
            self.server_path,
            f"0.0.0.0:{port_no}",
            self.cert_path,
            self.key_path
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        # s2n-quic echo client takes positional arguments: [SERVER_ADDR] [CERT]
        # Note: Client only needs the CA/Cert to verify the server
        return [
            "timeout", str(duration_s + 60),
            self.client_path,
            f"{self.server_ip}:{port_no}",
            self.cert_path
        ]

    @staticmethod
    def get_cc_algos():
        # Standard example binary uses the default provider (Cubic)
        return [S2NQuic.CUBIC , S2NQuic.BBR]