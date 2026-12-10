#!/usr/bin/env python3
"""Download the 3 kexts missing from this repo, verify SHA-256, put them in EFI/OC/Kexts/.

Method copied from mzhsy1/WUJIE14XA-Tahoe-EFI (assemble-efi.py + components.json):
each upstream ZIP is downloaded, its SHA-256 is checked, then every extracted
file is checked again against the per-file SHA-256 in components.json.
Nothing downloaded here is executed - files are only hashed and copied.

Usage (run in this repo root, Python 3, stdlib only, needs internet):
    python3 assemble-efi.py              # download + verify + install the 3 kexts
    python3 assemble-efi.py --verify-only  # only check what is already in EFI/OC/Kexts/
    python3 assemble-efi.py --force      # re-download even if a kext already exists
    python3 assemble-efi.py --zip WUJIE14XA-8745HS-EFI-complete.zip
                                         # after installing, zip the whole repo for USB use

The 3 kexts (see MISSING-KEXTS.md for why they are not in the repo):
    PhxBringup 0.4.0-alpha  - luuumi-dev/nullarc
    AMFIPass   1.4.1        - Dortania OpenCore-Legacy-Patcher payloads
    SimpleHDA  1.0.2        - laobamac/SimpleHDA (RELEASE; 1.0.3 is a prerelease)

After this script succeeds, still do the other two pre-boot steps by hand:
    1. Fill in your own SMBIOS (GenSMBIOS, MacBookPro16,1; ROM = YT6801 MAC).
    2. USB test boot first; install-phase boot-args are in GUIDE.md.
"""

import argparse
import hashlib
import io
import json
import plistlib
import sys
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
COMPONENTS = ROOT / "components.json"
CONFIG = ROOT / "EFI" / "OC" / "config.plist"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify(data: bytes, expected: str, name: str) -> bytes:
    if sha256(data) != expected:
        raise ValueError(f"SHA-256 mismatch: {name}")
    return data


def download_component(component: dict) -> dict:
    """Download one ZIP, verify it, return {target_path: bytes}."""
    url = component["url"]
    request = Request(url, headers={"User-Agent": "WUJIE14XA-8745HS-Hackintosh-EFI"})
    with urlopen(request, timeout=60) as response:
        data = verify(response.read(), component["sha256"], url)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {
            target: verify(archive.read(info["member"]), info["sha256"], target)
            for target, info in component["files"].items()
        }


def local_matches(component: dict) -> bool:
    """True if every file of this component already exists locally with the right hash."""
    for target, info in component["files"].items():
        path = ROOT / target
        if not path.is_file():
            return False
        if sha256(path.read_bytes()) != info["sha256"]:
            return False
    return True


def validate() -> None:
    """Check config.plist: every enabled Kernel Add entry must exist on disk."""
    config = plistlib.loads(CONFIG.read_bytes())
    missing = []
    for entry in config["Kernel"]["Add"]:
        if not entry.get("Enabled"):
            continue
        for key in ("PlistPath", "ExecutablePath"):
            if entry.get(key):
                path = ROOT / "EFI" / "OC" / "Kexts" / entry["BundlePath"] / entry[key]
                if not path.is_file():
                    missing.append(str(path.relative_to(ROOT)))
    if missing:
        raise ValueError("Missing EFI files referenced by config.plist:\n  " + "\n  ".join(sorted(set(missing))))
    # SimpleHDA 1.0.2 requires DisableLinkeditJettison (its own README).
    if not config["Kernel"]["Quirks"].get("DisableLinkeditJettison"):
        print("WARNING: Kernel -> Quirks -> DisableLinkeditJettison is not true; "
              "SimpleHDA 1.0.2 requires it.", file=sys.stderr)


def make_zip(output: Path) -> None:
    if output.exists():
        raise ValueError(f"output already exists: {output}")
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(ROOT.rglob("*")):
            if not path.is_file():
                continue
            if ".git" in path.parts or path == output:
                continue
            rel = path.relative_to(ROOT).as_posix()
            entry = zipfile.ZipInfo(rel)
            entry.create_system = 3
            entry.external_attr = (0o100755 if rel.endswith(".command") or rel.endswith(".py") else 0o100644) << 16
            archive.writestr(entry, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    print(output.resolve())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only", action="store_true",
                        help="only check the 3 kexts already in EFI/OC/Kexts/, do not download")
    parser.add_argument("--force", action="store_true",
                        help="re-download even if a kext already exists and matches")
    parser.add_argument("--zip", type=Path, default=None,
                        help="after installing, zip the whole repo to this file")
    args = parser.parse_args()

    components = json.loads(COMPONENTS.read_text(encoding="utf-8"))
    if args.verify_only:
        ok = True
        for component in components:
            good = local_matches(component)
            ok = ok and good
            print(f"{component['name']} {component['version']}: "
                  f"{'OK' if good else 'MISSING or HASH MISMATCH'}")
        return 0 if ok else 1
    for component in components:
        name = f"{component['name']} {component['version']}"
        if local_matches(component) and not args.force:
            print(f"{name}: already present, hash OK, skipped")
            continue
        print(f"{name}: downloading {component['url']}")
        files = download_component(component)
        for target, data in sorted(files.items()):
            path = ROOT / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            print(f"  wrote {target}")

    validate()
    print("validate: config.plist references all present (3 missing kexts now installed).")
    if args.zip:
        make_zip(args.zip)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
