import os
import shutil
import tempfile
import uuid
import datetime
import subprocess
import sys

def get_work_dir(run_id=None):
    if run_id is None:
        run_id = str(uuid.uuid4())
    work_dir = os.path.join(tempfile.gettempdir(), "pctl", run_id)
    os.makedirs(work_dir, exist_ok=True)
    return work_dir

def get_pytest():
    result = subprocess.run(
        ["where", "python"],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        raise FileNotFoundError("System python not found")

    for path in result.stdout.splitlines():
        if "Scripts" in path and ".venv" in path.lower():
            continue
        if "AppData" in path and "Temp" in path:
            continue
        return [path, "-m", "pytest"]

    raise FileNotFoundError("Global python not found")