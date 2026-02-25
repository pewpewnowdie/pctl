import subprocess
import os
from unittest import result
from pctl.config import get_pytest, get_work_dir
from datetime import datetime
import json
from pctl.hashing import sha256
import shutil
from pprint import pprint
import sys

def parse_json(json_path):
  with open(json_path, "r") as f:
    data = json.load(f)

  result = {}
  duration_sec = data.get("duration", 0)
  minutes = int(duration_sec // 60)
  seconds = int(duration_sec % 60)
  duration = f"{minutes}m {seconds}s"
  result["total"] = data.get("summary", {}).get("total", 0)
  result["passed"] = data.get("summary", {}).get("passed", 0)
  result["failed"] = data.get("summary", {}).get("failed", 0)
  result["skipped"] = data.get("summary", {}).get("skipped", 0)
  result["tests"] = []
  root_dir = data.get("root", "")

  result["duration"] = duration
  for test in data.get("tests", []):
    test_result = {
      "name": test.get("nodeid", "").split("::")[-1],
      "file_path": os.path.relpath(test.get("nodeid", "").split("::")[0], root_dir),
      "status": test.get("outcome", ""),
      "duration": test.get("duration", 0),
      "error_message": test.get("call", {}).get("longrepr", ""),
      "stdout": test.get("call", {}).get("stdout", ""),
      "stderr": test.get("call", {}).get("stderr", ""),
    }
    result["tests"].append(test_result)

  return result


def run(pytest_args, run_id):
  work_dir = get_work_dir(run_id if run_id else None)
  os.makedirs(work_dir, exist_ok=True)

  json_path = os.path.join(work_dir, "result.json")
  log_path = os.path.join(work_dir, "pytest.log")
  report_path = os.path.join(work_dir, "report")
  html_path = os.path.join(report_path, "index.html")

  pytest_cmd = get_pytest() + pytest_args + ["--json-report", f"--json-report-file={json_path}", f"--html={html_path}"]

  proc = subprocess.Popen(
    pytest_cmd,
    stdout=subprocess.PIPE, 
    stderr=subprocess.STDOUT, 
    text=True, bufsize=1, 
    creationflags=subprocess.CREATE_NO_WINDOW
  )

  for line in proc.stdout:
    print(line, end="")
    with open(log_path, "a") as f:
      f.write(line)

  proc.wait()
  if proc.returncode == 4:
    print("[red]Error: pytest command line usage error.[/red]")
    sys.exit(4)
  if proc.returncode == 3:
    print("[red]Error: An internal error happened while executing tests.[/red]")
    sys.exit(3)
  if proc.returncode == 5:
    print("[red]Error: No tests found.[/red]")
    sys.exit(5)

  shutil.make_archive(report_path, "zip", report_path)

  result = parse_json(json_path)
  result['exit_code'] = proc.returncode
  result['json_path'] = json_path
  result['log_path'] = log_path
  result['report_path'] = os.path.join(work_dir, "report.zip")
  result['artifacts'] = {'json_hash': sha256(json_path),
                         'log_hash': sha256(log_path),
                         'report_hash': sha256(os.path.join(work_dir, "report.zip"))}
  result['ended_at'] = datetime.utcnow().isoformat() + "Z"

  return result