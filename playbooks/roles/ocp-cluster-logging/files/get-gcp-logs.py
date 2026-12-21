import sys
import json
import os
import time

def get_session(key_path):
    try:
        from google.oauth2 import service_account
        import google.auth.transport.requests
        import requests

        scopes = [
            'https://www.googleapis.com/auth/logging.read',
            'https://www.googleapis.com/auth/logging.admin',
            'https://www.googleapis.com/auth/cloud-platform'
        ]
        creds = service_account.Credentials.from_service_account_file(key_path, scopes=scopes)
        auth_req = google.auth.transport.requests.Request()
        creds.refresh(auth_req)

        session = requests.Session()
        session.headers.update({
            'Authorization': f'Bearer {creds.token}',
            'Content-Type': 'application/json'
        })
        return session
    except Exception as e:
        print(f"Failed to authenticate with GCP service account: {e}", file=sys.stderr)
        sys.exit(1)

def fetch_logs(session, project_id, log_id_prefix, output_dir):
    gcp_output_dir = os.path.join(output_dir, "gcp")
    os.makedirs(gcp_output_dir, exist_ok=True)

    streams = [
        {"short": "app", "log_type": "application", "file": "application"},
        {"short": "audit", "log_type": "audit", "file": "audit"},
        {"short": "infra", "log_type": "infrastructure", "file": "infrastructure"}
    ]

    url = "https://logging.googleapis.com/v2/entries:list"

    for item in streams:
        log_id = f"{log_id_prefix}-{item['short']}"
        filter_str = f'logName="projects/{project_id}/logs/{log_id}" AND jsonPayload.log_type="{item["log_type"]}"'
        payload = {
            "resourceNames": [f"projects/{project_id}"],
            "filter": filter_str,
            "orderBy": "timestamp desc",
            "pageSize": 3
        }

        outfile = os.path.join(gcp_output_dir, f"{item['file']}.txt")
        found = False

        for attempt in range(8):
            try:
                resp = session.post(url, json=payload, timeout=30)
                if resp.status_code == 200:
                    data = resp.json()
                    entries = data.get("entries", [])
                    if entries:
                        with open(outfile, "w") as fp:
                            json.dump(entries, fp, indent=2)
                        print(f"Successfully saved {len(entries)} entries to {outfile}")
                        found = True
                        break
                    else:
                        print(f"Waiting for {item['short']} logs... (attempt {attempt+1}/8)")
                else:
                    print(f"GCP API returned {resp.status_code}: {resp.text}", file=sys.stderr)
            except Exception as e:
                print(f"Error querying GCP Logging API (attempt {attempt+1}/8): {e}", file=sys.stderr)
            time.sleep(15)

        if not found:
            print(f"Warning: No {item['short']} logs received from GCP.", file=sys.stderr)

def delete_logs(session, project_id, log_id_prefix):
    import urllib.parse
    for short in ["app", "infra", "audit"]:
        log_id = f"{log_id_prefix}-{short}"
        encoded_log_id = urllib.parse.quote(log_id, safe='')
        url = f"https://logging.googleapis.com/v2/projects/{project_id}/logs/{encoded_log_id}"
        try:
            resp = session.delete(url, timeout=30)
            if resp.status_code in [200, 204]:
                print(f"Successfully deleted log {log_id} from GCP.")
            else:
                print(f"GCP API returned {resp.status_code} deleting {log_id}: {resp.text}")
        except Exception as e:
            print(f"Note: Could not delete log {log_id}: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 5:
        print("Usage: python3 get-gcp-logs.py <key_path> <project_id> <log_id_prefix> <output_dir> [fetch|delete|all]")
        sys.exit(1)

    key_path = sys.argv[1]
    project_id = sys.argv[2]
    log_id_prefix = sys.argv[3]
    output_dir = sys.argv[4]
    action = sys.argv[5] if len(sys.argv) > 5 else "all"

    session = get_session(key_path)

    if action in ["fetch", "all"]:
        fetch_logs(session, project_id, log_id_prefix, output_dir)

    if action in ["delete", "all"]:
        delete_logs(session, project_id, log_id_prefix)
