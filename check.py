"""Check packages with the browser's own manifest parser. No installation or live requests."""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("binary", nargs="?", default="budeul-browser")
    parser.add_argument("--require-visits", action="store_true")
    args = parser.parse_args()
    binary = args.binary
    root = Path(__file__).resolve().parent
    names = set()
    ids = set()
    for file in sorted(root.rglob("plugin.json")):
        result = subprocess.check_output([binary, "--json", "plugin", "check", file.parent], text=True)
        checked = json.loads(result)
        package = checked["id"]
        if package == "navermap":
            base = json.loads(subprocess.check_output([binary, "--json", "plugin", "check", file]))
            if base["engine_api"] != 1 or base["version"] != "1.0.4" or checked["tools"] != base["tools"]:
                raise SystemExit("Unexpected Map compatibility package or tool names")
            if args.require_visits or checked["engine_api"] == 2:
                extended = file.with_name("plugin.v2.json")
                direct = json.loads(subprocess.check_output([binary, "--json", "plugin", "check", extended]))
                if checked != direct or checked["engine_api"] != 2 or checked["version"] != "1.1.0":
                    raise SystemExit("Expected Map 1.1.0 with engine API 2")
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
