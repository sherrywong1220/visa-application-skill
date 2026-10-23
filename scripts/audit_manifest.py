#!/usr/bin/env python3
"""Read-only audit of local versions and an explicitly scoped portal inventory."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys


def audit(data, base):
    errors, pending = [], []
    checks = []
    inventory = data.get("portal_inventory", {})
    names = inventory.get("filenames", [])
    if not isinstance(names, list) or not all(isinstance(n, str) and n for n in names):
        raise ValueError("portal_inventory.filenames must be a list of nonempty strings")
    counts = Counter(names)
    for name, count in counts.items():
        if count > 1:
            errors.append(f"Duplicate portal filename ({count}): {name}; inspect versions")
    if inventory.get("declared_count") != len(names):
        errors.append("Portal declared_count differs from enumerated filenames")
    if not inventory.get("source") or not inventory.get("observed_at"):
        errors.append("Inventory requires source evidence and observed_at")
    scope = inventory.get("scope")
    if scope == "visible_categories":
        pending.append("Only visible categories observed; hidden attachments are not excluded")
    elif scope != "all_application_records":
        errors.append("Inventory scope must be visible_categories or all_application_records")

    entries = data.get("files")
    if not isinstance(entries, list) or not entries:
        raise ValueError("files must be a nonempty list")
    ids, expected = set(), set()
    for entry in entries:
        identifier = entry.get("id")
        name = entry.get("portal_filename")
        if not identifier or identifier in ids:
            errors.append(f"Missing or duplicate file id: {identifier}")
        ids.add(identifier)
        if not isinstance(name, str) or not name:
            errors.append(f"{identifier}: missing portal_filename")
            continue
        disposition = entry.get("disposition")
        if disposition == "remove":
            deletion = entry.get("deletion", {})
            if not deletion.get("action_executed") or not deletion.get("evidence"):
                errors.append(f"{name}: no evidence of an explicit delete action")
            if name in counts:
                errors.append(f"{name}: intended deletion is still in portal inventory")
            checks.append({"file": name, "disposition": "remove", "visible": name in counts})
            continue
        if disposition != "active":
            errors.append(f"{name}: disposition must be active or remove")
            continue
        expected.add(name)
        raw_path = entry.get("path")
        if not raw_path:
            errors.append(f"{name}: missing local path")
            continue
        path = Path(raw_path).expanduser()
        path = path if path.is_absolute() else base / path
        if not path.is_file():
            errors.append(f"{name}: local file not found: {path}")
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if not re.fullmatch(r"[0-9a-f]{64}", str(entry.get("sha256", ""))):
            errors.append(f"{name}: sha256 must be an actual 64-character lowercase hash")
        elif digest != entry["sha256"]:
            errors.append(f"{name}: current local bytes differ from manifest sha256")
        limit = entry.get("max_bytes")
        if limit is not None:
            if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
                errors.append(f"{name}: max_bytes must be a positive integer")
            elif path.stat().st_size > limit:
                errors.append(f"{name}: exceeds configured file-size limit")
        upload = entry.get("upload", {})
        if upload.get("status") != "received" or not upload.get("evidence"):
            errors.append(f"{name}: upload lacks received status/evidence")
        if upload.get("uploaded_sha256") != digest:
            errors.append(f"{name}: recorded upload version differs from current local file")
        if name not in counts:
            errors.append(f"{name}: active file is absent from observed portal inventory")
        checks.append({"file": name, "sha256": digest, "bytes": path.stat().st_size})
    for name in sorted(set(names) - expected):
        if not any(f.get("disposition") == "remove" and f.get("portal_filename") == name for f in entries):
            errors.append(f"Unexpected portal attachment: {name}")
    status = "inconsistent" if errors else "incomplete" if pending else "checks_passed"
    return {"status": status, "application_ref": data.get("application_ref"),
            "scope": scope, "errors": errors, "pending": pending, "checks": checks,
            "limits": "Uses supplied observations; does not verify portal access, remote bytes, PDF rendering, or permission to submit."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        result = audit(json.loads(args.manifest.read_text()), args.manifest.resolve().parent)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(json.dumps({"status": "input_error", "error_type": type(exc).__name__,
                          "detail": str(exc)}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["errors"] else 2 if result["pending"] else 0


if __name__ == "__main__":
    sys.exit(main())
