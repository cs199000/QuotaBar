"""Generate the repository navigation page without requiring Xcode."""
import argparse
from itertools import groupby
from pathlib import Path
from subprocess import check_output
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "files.md"


def render():
    # Include new files before staging and skip tracked files deleted locally.
    raw = check_output(["git", "ls-files", "-z", "--cached", "--others",
                        "--exclude-standard", "--", "Sources", "Tests", "Scripts",
                        "Resources", ".github/workflows", "Package.swift"], cwd=ROOT)
    paths = {Path(name) for name in raw.decode().split("\0") if name}
    files = [p for p in paths if (ROOT / p).is_file() and
             p.suffix in {".swift", ".py", ".sh", ".cjs", ".plist", ".entitlements",
                          ".xcconfig", ".pbxproj", ".yml", ".yaml"}]
    lines = ["# macOS 源码与工程文件索引", "", "[维护指南](maintenance.md) · "
             "由 `python3 Scripts/project_index.py` 生成，图片、字体和音效见维护指南。", ""]
    for folder, group in groupby(sorted(files, key=lambda p: (p.parent, p.name)), key=lambda p: p.parent):
        entries = list(group)
        lines.extend([f"## {folder if folder.parts else '仓库根目录'} ({len(entries)})", ""])
        lines.extend(f"- [{p.name}](../{quote(str(p))})" for p in entries)
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the index is stale")
    args = parser.parse_args()
    content = render()
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
            raise SystemExit("Run python3 Scripts/project_index.py to update docs/files.md")
    else:
        OUTPUT.write_text(content, encoding="utf-8")
