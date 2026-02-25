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
    global_python = os.path.join(sys.base_prefix, "python.exe")
    result = subprocess.run(
        [global_python, "-m", "pytest", "--version"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise FileNotFoundError("Global pytest not found")
    return [global_python, "-m", "pytest"]