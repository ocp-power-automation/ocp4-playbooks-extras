#!/usr/bin/env python3
import sys
import os
import json

RESOURCE_DISPLAY_NAMES = {
    "cloudwatch": "CloudWatch",
    "elasticsearch": "Elastic search:",
    "kafka": "Kafka:",
    "loki": "Loki:",
    "lokistack": "Lokistack:",
    "syslog": "syslog",
    "gcp": "GCP:"
}

ORDERED_RESOURCES = [
    "cloudwatch",
    "elasticsearch",
    "kafka",
    "loki",
    "lokistack",
    "syslog",
    "gcp"
]

def extract_single_sample(content, log_type, label):
    """Extract exactly one clean log sample containing the version label or matching log type."""
    content = content.strip()
    if not content:
        return "No logs found."

    # Case 1: Elasticsearch query response with hits
    try:
        data = json.loads(content)
        if isinstance(data, dict):
            # Check Elasticsearch hits
            if "hits" in data and "hits" in data["hits"]:
                hits = data["hits"]["hits"]
                if hits:
                    for h in hits:
                        raw_h = json.dumps(h)
                        if label and label in raw_h:
                            return json.dumps(h.get("_source", h))
                    return json.dumps(hits[0].get("_source", hits[0]))

            # Check Loki stream query result
            if "data" in data and "result" in data["data"]:
                results = data["data"]["result"]
                if results and "values" in results[0] and results[0]["values"]:
                    values = results[0]["values"]
                    for v in values:
                        val_str = v[1] if isinstance(v, (list, tuple)) and len(v) > 1 else str(v)
                        if label and label in val_str:
                            return val_str
                    first_val = values[0]
                    return first_val[1] if isinstance(first_val, (list, tuple)) and len(first_val) > 1 else str(first_val)

        # Case 2: List of entries (like GCP entries or raw array)
        if isinstance(data, list) and len(data) > 0:
            for item in data:
                item_str = json.dumps(item)
                if label and label in item_str:
                    return item_str
            return json.dumps(data[0])
    except Exception:
        pass

    # Case 3: Line-by-line (e.g. Syslog, CloudWatch stringified events, raw JSON lines)
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    if not lines:
        return "No logs found."

    # Find line containing label
    if label:
        for line in lines:
            if label in line:
                return line

    # Find line containing log_type
    for line in lines:
        if log_type in line:
            return line

    return lines[0]

def main():
    if len(sys.argv) < 2:
        print("Usage: aggregate-logs.py <cl_log_dir> [log_label]")
        sys.exit(1)

    log_dir = sys.argv[1]
    label = sys.argv[2] if len(sys.argv) > 2 else "aggregated_logs"

    # Destination file name is <label>.txt
    output_filename = f"{label}.txt"
    output_path = os.path.join(log_dir, output_filename)

    available_dirs = [d for d in os.listdir(log_dir) if os.path.isdir(os.path.join(log_dir, d))]

    # Exclude fluentd and kibana
    ordered = [r for r in ORDERED_RESOURCES if r in available_dirs and r not in ["fluentd", "kibana-ldap", "kibana"]]

    log_sections = [
        ("application", "Application logs:"),
        ("audit", "Audit logs:"),
        ("infrastructure", "Infra logs:")
    ]

    output_blocks = []

    for res in ordered:
        res_dir = os.path.join(log_dir, res)
        # Check if resource directory has any log files
        has_logs = any(
            os.path.isfile(os.path.join(res_dir, f"{stype}.txt")) and os.path.getsize(os.path.join(res_dir, f"{stype}.txt")) > 0
            for stype, _ in log_sections
        )
        if not has_logs:
            continue

        res_header = RESOURCE_DISPLAY_NAMES.get(res, res.capitalize() + ":")
        res_block = [res_header, ""]

        for stype, stitle in log_sections:
            file_path = os.path.join(res_dir, f"{stype}.txt")
            if os.path.isfile(file_path):
                with open(file_path, "r", errors="ignore") as fp:
                    content = fp.read()
                sample = extract_single_sample(content, stype, label)
            else:
                sample = "No logs found."

            res_block.append(stitle)
            res_block.append("")
            res_block.append(sample)
            res_block.append("")

        output_blocks.append("\n".join(res_block).rstrip())

    final_content = "\n\n".join(output_blocks) + "\n"

    with open(output_path, "w") as fp:
        fp.write(final_content)

    print(f"\n[+] Generated consolidated log file: {output_path}\n")
    print(final_content)

if __name__ == "__main__":
    main()
