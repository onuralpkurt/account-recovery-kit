"""Validation and reporting for safe, offline recovery checklist data."""
import json, os
from pathlib import Path

FIELDS={"label","mfa_configured","recovery_email_configured","recovery_phone_configured","backup_location_hint"}
STATUSES=("mfa_configured","recovery_email_configured","recovery_phone_configured")
SECRET_TERMS=("password","recovery_code","recovery codes","secret_key","seed","token_value","private_key")

def validate(data):
    errors=[]
    if not isinstance(data,dict) or set(data)!={"version","accounts"} or data.get("version")!=1 or not isinstance(data.get("accounts"),list): return ["document must contain version 1 and an accounts array only"]
    for i,a in enumerate(data["accounts"],1):
        prefix=f"account {i}"
        if not isinstance(a,dict) or set(a)!=FIELDS: errors.append(f"{prefix}: fields do not match schema"); continue
        if not isinstance(a["label"],str) or not a["label"].strip(): errors.append(f"{prefix}: label must be non-empty text")
        for field in STATUSES:
            if type(a[field]) is not bool: errors.append(f"{prefix}: {field} must be Boolean")
        if a["backup_location_hint"] is not None and not isinstance(a["backup_location_hint"],str): errors.append(f"{prefix}: backup_location_hint must be text or null")
        # Reject explicitly secret-like field names; fixed schema prevents such fields already.
        if isinstance(a,dict) and any(any(term in k.lower() for term in SECRET_TERMS) for k in a if k not in FIELDS): errors.append(f"{prefix}: secret-like field is prohibited")
    return errors

def missing_paths(data):
    gaps=[]
    for a in data.get("accounts",[]):
        missing=[name.replace("_configured", "").replace("_", " ") for name in STATUSES[1:] if a.get(name) is not True]
        if missing: gaps.append((a.get("label","(unlabeled)"),missing))
    return gaps

def load(path):
    with Path(path).expanduser().open(encoding="utf-8") as f: data=json.load(f)
    errors=validate(data)
    if errors: raise ValueError("; ".join(errors))
    return data

def create_template(path):
    dest=Path(path).expanduser(); dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    try: os.chmod(dest.parent,0o700)
    except OSError: pass
    data={"version":1,"accounts":[]}
    fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f: json.dump(data,f,indent=2); f.write("\n")
    try: os.chmod(dest,0o600)
    except OSError: pass

def export_markdown(data,path):
    lines=["# Recovery readiness summary","","Backup-location hints are redacted. Do not store recovery codes or passwords here.",""]
    for a in data["accounts"]:
        lines += [f"## {a['label']}","",f"- MFA configured: {'yes' if a['mfa_configured'] else 'no'}",f"- Recovery email configured: {'yes' if a['recovery_email_configured'] else 'no'}",f"- Recovery phone configured: {'yes' if a['recovery_phone_configured'] else 'no'}",f"- Backup-location hint: {'[redacted]' if a['backup_location_hint'] else 'not recorded'}",""]
    gaps=missing_paths(data)
    rows=[]
    for label,missing in gaps:
        safe_label=label.replace("|","\\|")
        rows.append("| {} | {} |".format(safe_label,", ".join(missing)))
    summary="No missing recovery email or phone status recorded." if not gaps else "| Account | Missing |\n|---|---|\n"+"\n".join(rows)
    lines += ["## Missing recovery paths","",summary,""]
    dest=Path(path).expanduser(); dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as f:f.write("\n".join(lines))
    try:os.chmod(dest,0o600)
    except OSError:pass
