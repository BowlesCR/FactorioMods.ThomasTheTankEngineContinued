"""Package the mod into one Factorio-compatible zip per supported game version.

src/info.json holds the version as <factorio major>.<factorio minor>.<mod revision>,
e.g. 2.1.0. Each target gets the same revision with its own game version
(2.1.0, 2.0.0, 1.1.0). Factorio reads mod versions as three plain integers, not SemVer.
"""

import json
import pathlib
import re
import zipfile

# Adding a target? Also add an "Attach <version> zip" step to .github/workflows/ci.yml.
TARGETS = ["2.1", "2.0", "1.1"]

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
EXTRA = [ROOT / "LICENSE", ROOT / "THIRD-PARTY-NOTICES.md"]
GENERATED = {"info.json", "changelog.txt"}


def target_version(target: str, info: dict) -> str:
    """The release version for a target: its Factorio version plus the mod revision."""
    return f"{target}.{info['version'].split('.')[2]}"


def zip_path(target: str, info: dict) -> pathlib.Path:
    return ROOT / "dist" / f"{info['name']}_{target_version(target, info)}.zip"


def build(target: str, info: dict, changelog: str) -> pathlib.Path:
    info = dict(
        info,
        version=target_version(target, info),
        factorio_version=target,
        dependencies=[f"base >= {target}"],
    )
    # Rewrite every changelog entry's "Version: X.Y.R" to the target's X.Y.
    changelog = re.sub(
        r"^Version: \d+\.\d+\.(\d+)$", rf"Version: {target}.\1", changelog, flags=re.M
    )

    out = zip_path(target, info)
    top = out.stem
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            f"{top}/info.json", json.dumps(info, indent=2, ensure_ascii=False) + "\n"
        )
        zf.writestr(f"{top}/changelog.txt", changelog)
        for f in sorted(SRC.rglob("*")):
            rel = f.relative_to(SRC).as_posix()
            if f.is_file() and rel not in GENERATED:
                zf.write(f, f"{top}/{rel}")
        for f in EXTRA:
            zf.write(f, f"{top}/{f.name}")
    return out


def main() -> None:
    info = json.loads((SRC / "info.json").read_text(encoding="utf-8"))
    changelog = (SRC / "changelog.txt").read_text(encoding="utf-8")
    (ROOT / "dist").mkdir(exist_ok=True)
    for target in TARGETS:
        print(build(target, info, changelog))


if __name__ == "__main__":
    main()
