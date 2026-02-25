import requests
import json
from pprint import pprint

BASE_URL = "http://localhost:8080"

def login(username, password):
    url = f"{BASE_URL}/auth/login"
    payload = {"username": username, "password": password}
    response = requests.post(url, json=payload)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        return None
    
def get_projects(access_token):
  projects_response = requests.get(
      f"{BASE_URL}/projects",
      headers={
          "Authorization": f"Bearer {access_token}"
      }
  )
  if projects_response.status_code == 200:
      return projects_response.json()
  else:
    return None
  
def start_test(meta, access_token):
  url = f"{BASE_URL}/pytest_runs/start"
  payload = {
    "project_key": meta.get("project_key"),
    "release": meta.get("release"),
    "run_name": meta.get("run_name"),
    "host": meta.get("host"),
    "pytest_version": meta.get("pytest_version"),
    "start_time": meta.get("start_time"),
  }
  response = requests.post(url, json=payload, headers={"Authorization": f"Bearer {access_token}"})
  if response.ok:
    return response.json()
  else:
     return None
  
def stop_test(run_id, meta, upload_token, access_token):
  url = f"{BASE_URL}/pytest_runs/stop/{run_id}"
  headers={"Authorization": f"Bearer {access_token}",
           "X-Run-Token": upload_token}
  response = requests.post(
     url, 
     data={
      "metadata": json.dumps(meta),
     },
     files={
       "json_file": open(meta.get("json_path"), "rb"),
       "log": open(meta.get("log_path"), "rb"),
       "report_zip": open(meta.get("report_path"), "rb"),
     }, 
     headers=headers
  )
  if response.ok:
    return response.json()
  else:
     return None