import argparse
from .core import create_template, load, missing_paths, export_markdown

def main():
    p=argparse.ArgumentParser(prog="recovery-kit",description="Offline recovery readiness checklist; never stores codes or passwords.")
    s=p.add_subparsers(dest="command",required=True)
    init=s.add_parser("init"); init.add_argument("--output",required=True)
    check=s.add_parser("check"); check.add_argument("file")
    exp=s.add_parser("export"); exp.add_argument("file"); exp.add_argument("--output",required=True)
    a=p.parse_args()
    try:
        if a.command=="init": create_template(a.output); print(f"Created empty checklist: {a.output}")
        elif a.command=="check":
            gaps=missing_paths(load(a.file))
            if not gaps: print("No missing recovery email or phone status recorded."); return
            for label,missing in gaps: print(f"{label}: missing {', '.join(missing)}")
            raise SystemExit(1)
        else: export_markdown(load(a.file),a.output); print(f"Wrote redacted summary: {a.output}")
    except (ValueError,OSError) as e: p.error(str(e))
