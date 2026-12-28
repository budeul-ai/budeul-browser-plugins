"""Check packages with the browser's own manifest parser. No installation or live requests."""
import argparse
import json
from pathlib import Path
import subprocess


def check_map(binary, file, checked, require_visits):
    if file.with_name("plugin.v2.json").exists() or file.with_name("plugin.v2.json").is_symlink():
        raise SystemExit("Map uses one canonical plugin.json")
    direct = json.loads(subprocess.check_output([binary, "--json", "plugin", "check", file]))
    if checked != direct or checked["engine_api"] != 2 or checked["version"] != "1.1.1":
        raise SystemExit("Expected Map 1.1.1 with engine API 2")
    if checked["tools"] != ["navermap_search", "navermap_detail"]:
        raise SystemExit("Unexpected Map tools")
    rules = json.loads(file.read_text(encoding="utf-8"))["visit"]
    headings = rules["menu_headings"]
    expected = {label + end for label in ("추천 메뉴", "전체 메뉴", "메뉴") for end in ("", " ·")}
    if set(headings) != expected or len(headings) != len(expected):
        raise SystemExit("Check the Map headings with and without segmented counts")
    if require_visits:
        scope = checked["permissions"]
        paths = {f"/{kind}/{{id}}/menu{suffix}" for kind in ("place", "restaurant") for suffix in ("", "/list")}
        if (
            scope["session"] != "public"
            or set(scope["origins"]) != {"https://map.naver.com", "https://pcmap.place.naver.com"}
            or set(scope["actions"]) != {"navigate", "read", "fill", "press", "click"}
            or set(scope["menu_paths"]) != paths
            or scope["directions_path"] != "/p/directions"
        ):
            raise SystemExit("Review changes to Map origins, actions and visit paths")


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
            check_map(binary, file, checked, args.require_visits)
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
