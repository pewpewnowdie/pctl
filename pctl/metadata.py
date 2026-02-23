import socket
from datetime import datetime
import subprocess

def collect():
    pytest_version = subprocess.run(["pytest", "--version"], capture_output=True, text=True).stdout.strip()
    metadata = {
        "host": socket.gethostname(),
        "start_time": datetime.now().isoformat(),
        "pytest_version": pytest_version.split(" ")[1] if "pytest" in pytest_version else "unknown"
    }
    return metadata
