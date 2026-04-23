import subprocess
from utils.remote_cmd import get_remote_cmd
from stacks.stack import Stack

class Quinn(Stack):
    NAME = "quinn"

    # Quinn uses the 'rustls' default which is typically Cubic.
    # Note: Standard Quinn examples do not have a CLI flag to switch CCAs.
    CUBIC = "cubic"
    RENO = "reno"  # change the /home/aarush/quinn/quinn-proto/src/config/transport.rs  line 389 to change cca
    BBR = "bbr"

    def __init__(self, server_ip, server_hostname, server_pw_path,
                 server_path, client_path):
        self.server_ip = server_ip
        self.server_hostname = server_hostname
        # server_path/client_path should point to the Quinn root directory 
        # where the Cargo.toml lives to use 'cargo run'
        self.server_path = server_path 
        self.client_path = client_path
        self.cert_path = "/home/aarush/cert.der" # Should be the .der file for Quinn

    def run_remote_server(self, port_no, cc_algo, duration_s):
        cmd = self.run_server_cmd(port_no, cc_algo, duration_s)
        cmd = get_remote_cmd(self.server_hostname, cmd)
        return subprocess.Popen(cmd)

    def run_client(self, port_no, cc_algo, duration_s):
        cmd = self.run_client_cmd(port_no, cc_algo, duration_s)
        return subprocess.Popen(cmd)

    def run_server_cmd(self, port_no, cc_algo, duration_s):
        # Format: cargo run --example server -- --listen [ADDR] [DIR]
        return [
            "timeout", str(duration_s + 60),
            "/home/aarush/.cargo/bin/cargo", "run",
            "-p", "quinn",
            "--manifest-path", f"{self.server_path}/Cargo.toml",
            "--example", "server", "--",
            "--listen", f"0.0.0.0:{port_no}",
            "/home/aarush/"
        ]

    def run_client_cmd(self, port_no, cc_algo, duration_s):
        # Format: cargo run --example client -- [URL] --host [SNI] --ca [CERT]
        return [
            "timeout", str(duration_s + 60),
            "/home/aarush/.cargo/bin/cargo", "run",
            "-p", "quinn",
            "--manifest-path", f"{self.client_path}/Cargo.toml",
            "--example", "client", "--",
            f"https://{self.server_ip}:{port_no}/index.html",
            "--host", "localhost",
            "--ca", self.cert_path
        ]

    @staticmethod
    def get_cc_algos():
        return [Quinn.CUBIC,Quinn.BBR,Quinn.RENO]