"""Check packages with the browser's own manifest parser. No installation or live requests."""
import json
from pathlib import Path
import subprocess
import sys


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else "budeul-browser"
    root = Path(__file__).resolve().parent
    names = set()
    ids = set()
    for file in sorted(root.rglob("plugin.json")):
        result = subprocess.check_output([binary, "--json", "plugin", "check", file.parent], text=True)
        checked = json.loads(result)
        package = checked["id"]
        if not checked["valid"] or package in ids or names.intersection(checked["tools"]):
            raise SystemExit(f"Duplicate or invalid package {file.relative_to(root)}")
        if file.parent.parent == root and package != file.parent.name:
            raise SystemExit(f"Official package ID must match the directory {file.parent.name}")
        ids.add(package)
        names.update(checked["tools"])
        print(f"{package}@{checked['version']}  {', '.join(checked['tools'])}")
    if not {"navermap", "navershopping", "acme-erp"} <= ids:
        raise SystemExit("Missing public package or example")


if __name__ == "__main__":
    main()
