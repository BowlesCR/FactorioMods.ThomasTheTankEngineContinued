"""Upload the built release zips to the Factorio mod portal.

Uses the Mod upload API (https://wiki.factorio.com/Mod_upload_API). Needs an API key
with the "ModPortal: Upload Mods" usage from https://factorio.com/profile, in the
FACTORIO_API_KEY environment variable.

Releases go up oldest Factorio version first, so the newest game version's release
is uploaded last and the portal's "Latest Version" points at it. Versions that are
already on the portal are skipped, so a re-run after a partial failure resumes.

    python upload.py                     # build, then show what would be uploaded
    python upload.py --yes               # build and upload
    python upload.py --no-build --yes    # upload zips already in dist/ (e.g. from CI)
"""

import argparse
import json
import os
import pathlib
import sys

import requests

import build

PORTAL = "https://mods.factorio.com"
TIMEOUT = 120

session = requests.Session()
session.headers["User-Agent"] = "mod-release-uploader"


class PortalError(Exception):
    pass


def check(resp: requests.Response) -> dict:
    """Return the JSON body, or raise PortalError with the portal's error message."""
    try:
        body = resp.json()
    except ValueError:
        body = resp.text
    if not resp.ok or (isinstance(body, dict) and "error" in body):
        raise PortalError(
            f"HTTP {resp.status_code} from {resp.url.split('?')[0]}: {body}"
        )
    return body


def existing_versions(mod: str) -> set[str]:
    resp = session.get(f"{PORTAL}/api/mods/{mod}", timeout=TIMEOUT)
    if resp.status_code == 404:
        return set()  # not on the portal yet; init_upload will report UnknownMod
    return {r["version"] for r in check(resp).get("releases", [])}


def upload(mod: str, zip_path: pathlib.Path, api_key: str) -> None:
    init = check(
        session.post(
            f"{PORTAL}/api/v2/mods/releases/init_upload",
            headers={"Authorization": f"Bearer {api_key}"},
            data={"mod": mod},
            timeout=TIMEOUT,
        )
    )
    with zip_path.open("rb") as f:
        done = check(
            session.post(
                init["upload_url"],
                files={"file": (zip_path.name, f, "application/zip")},
                timeout=TIMEOUT,
            )
        )
    if not done.get("success"):
        raise PortalError(f"upload of {zip_path.name} failed: {done}")


def version_key(v: str) -> tuple[int, ...]:
    return tuple(int(p) for p in v.split("."))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--yes", action="store_true", help="actually upload (default is a dry run)"
    )
    parser.add_argument(
        "--no-build",
        action="store_true",
        help="use the zips already in dist/ instead of building them",
    )
    args = parser.parse_args()

    info = json.loads((build.SRC / "info.json").read_text(encoding="utf-8"))
    changelog = (build.SRC / "changelog.txt").read_text(encoding="utf-8")
    mod = info["name"]

    targets = sorted(build.TARGETS, key=version_key)  # newest last
    if args.no_build:
        zips = [build.zip_path(t, info) for t in targets]
        if missing := [z.name for z in zips if not z.is_file()]:
            print(f"Missing from dist/: {', '.join(missing)}", file=sys.stderr)
            return 2
    else:
        (build.ROOT / "dist").mkdir(exist_ok=True)
        zips = [build.build(t, info, changelog) for t in targets]

    try:
        on_portal = existing_versions(mod)
        plan = []
        for z in zips:
            skip = z.stem.rpartition("_")[2] in on_portal
            print(f"{'skip (already on portal)' if skip else 'upload'}: {z.name}")
            if not skip:
                plan.append(z)

        if not plan:
            print("Nothing to upload.")
            return 0
        if not args.yes:
            print("Dry run. Re-run with --yes to upload, in the order shown.")
            return 0

        if not (api_key := os.environ.get("FACTORIO_API_KEY", "").strip()):
            print(
                "Set FACTORIO_API_KEY (API key with 'ModPortal: Upload Mods'"
                " from factorio.com/profile).",
                file=sys.stderr,
            )
            return 2
        for z in plan:
            upload(mod, z, api_key)
            print(f"uploaded: {z.name}")
    except (PortalError, requests.RequestException) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
