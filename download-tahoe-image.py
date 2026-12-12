#!/usr/bin/env python3
"""Download the macOS Tahoe recovery image for the WUJIE14XA (8745HS) install.

Route A from GUIDE.md: online recovery installer, about 917 MB.
This script does three things, nothing else:
    1. Download OpenCorePkg 1.0.8 RELEASE zip from acidanthera GitHub,
       verify its SHA-256, extract only Utilities/macrecovery/.
    2. Run macrecovery.py with the Tahoe board-id, which downloads the
       recovery image straight from Apple (osrecovery.apple.com).
    3. Check that com.apple.recovery.boot/BaseSystem.dmg and
       BaseSystem.chunklist exist, print sizes and SHA-256.

Usage (Python 3, stdlib only, needs internet; Windows / macOS / Linux):
    py download-tahoe-image.py                 # Windows
    python3 download-tahoe-image.py            # macOS / Linux
    python3 download-tahoe-image.py --out-dir D:\\tahoe-recovery
    python3 download-tahoe-image.py --check-only   # only check an existing download
    python3 download-tahoe-image.py --force        # re-download even if image exists

Tahoe command used (Dortania OpenCore Install Guide, "Latest (Tahoe, 26)"):
    macrecovery.py -b Mac-CFF7D910A743CAAF -m 00000000000000000 -os latest download
The "-os latest" part is required: without it the same board-id gets Sequoia.
Do NOT use the P320 board-id Mac-937A206F2EE63C01 here; it now gets Sequoia 15.4.1.

After this script succeeds (see GUIDE.md for the full order):
    1. Run assemble-efi.py first so the 3 missing kexts are in EFI/OC/Kexts/.
    2. Fill in your own SMBIOS (MacBookPro16,1; ROM = YT6801 MAC).
    3. Format a 16 GB+ USB as FAT32 (GUID), copy EFI/ and
       com.apple.recovery.boot/ to the USB root.
    4. USB test boot. Recovery needs network to download the full system:
       YT6801 wired will NOT work there (its DEXT installs after macOS boots),
       so this route depends on MT7922 Wi-Fi working in recovery.
       No network in recovery = switch to the offline InstallAssistant.pkg
       route in GUIDE.md (about 18.4 GB, needs a Mac to make the USB).
"""

import argparse
import hashlib
import io
import subprocess
import sys
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

OC_VERSION = "1.0.8"
OC_ZIP = f"OpenCore-{OC_VERSION}-RELEASE.zip"
OC_URL = f"https://github.com/acidanthera/OpenCorePkg/releases/download/{OC_VERSION}/{OC_ZIP}"
# Verified by live download from the URL above on 2026-12-12 (10,544,084 bytes).
OC_SHA256 = "2011e8b7216ecb2645d97ea710df965947edd406846e92050b9bc4190be6d27b"
MACRECOVERY_MEMBERS = [
    "Utilities/macrecovery/macrecovery.py",
    "Utilities/macrecovery/boards.json",
    "Utilities/macrecovery/recovery_urls.txt",
]
BOARD_ID = "Mac-CFF7D910A743CAAF"   # Tahoe with -os latest; Sequoia without it
MLB = "00000000000000000"           # generic MLB: Apple serves the newest image for the board


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def image_files(out_dir: Path):
    boot = out_dir / "com.apple.recovery.boot"
    return boot / "BaseSystem.dmg", boot / "BaseSystem.chunklist"


def check_image(out_dir: Path) -> bool:
    dmg, chunklist = image_files(out_dir)
    ok = True
    for path in (dmg, chunklist):
        if path.is_file() and path.stat().st_size > 0:
            print(f"OK  {path}  {path.stat().st_size:,} bytes  sha256={sha256_file(path)}")
        else:
            print(f"MISSING  {path}")
            ok = False
    return ok


def fetch_macrecovery(out_dir: Path, force: bool) -> Path:
    """Download OpenCorePkg zip, verify SHA-256, extract macrecovery only."""
    tool_dir = out_dir / "macrecovery"
    script = tool_dir / "macrecovery.py"
    if script.is_file() and not force:
        print(f"macrecovery already present: {script}")
        return script
    print(f"Downloading {OC_URL}")
    request = Request(OC_URL, headers={"User-Agent": "WUJIE14XA-8745HS-Hackintosh-EFI"})
    with urlopen(request, timeout=120) as response:
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != OC_SHA256:
        raise ValueError(f"SHA-256 mismatch: {OC_ZIP}\n  expected {OC_SHA256}\n  got      {digest}")
    print(f"{OC_ZIP}: {len(data):,} bytes, SHA-256 OK")
    tool_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for member in MACRECOVERY_MEMBERS:
            target = tool_dir / Path(member).name
            target.write_bytes(archive.read(member))
            print(f"  extracted {target}")
    return script


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path("macos-tahoe-recovery"),
                        help="where to put the recovery image (default: ./macos-tahoe-recovery)")
    parser.add_argument("--check-only", action="store_true",
                        help="only check an existing download, do not download anything")
    parser.add_argument("--force", action="store_true",
                        help="re-download OpenCorePkg and the image even if they already exist")
    args = parser.parse_args()

    out_dir = args.out_dir.resolve()
    if args.check_only:
        return 0 if check_image(out_dir) else 1

    dmg, _ = image_files(out_dir)
    if dmg.is_file() and dmg.stat().st_size > 500 * 1024 * 1024 and not args.force:
        print(f"Recovery image already present, skipping download: {dmg}")
        print("Use --force to re-download.")
        return 0 if check_image(out_dir) else 1

    out_dir.mkdir(parents=True, exist_ok=True)
    script = fetch_macrecovery(out_dir, args.force)

    cmd = [sys.executable, str(script),
           "-b", BOARD_ID, "-m", MLB, "-os", "latest", "download"]
    print("Running:", " ".join(cmd))
    print(f"(working directory: {out_dir}; Apple serves the image, about 917 MB)")
    result = subprocess.run(cmd, cwd=out_dir)
    if result.returncode != 0:
        print(f"macrecovery exited with code {result.returncode}; image NOT downloaded.",
              file=sys.stderr)
        print("If macrecovery printed 'HTTP Error 403' from osrecovery.apple.com, "
              "Apple refused this network/IP (seen from datacenter/proxy egress). "
              "The board-id above is the Dortania Tahoe line; retry on a home "
              "network without VPN/proxy, check the system clock, or use the "
              "offline InstallAssistant.pkg route in GUIDE.md.",
              file=sys.stderr)
        return result.returncode

    if not check_image(out_dir):
        print("macrecovery finished but BaseSystem files are missing; do not use this USB.",
              file=sys.stderr)
        return 1

    print()
    print("Next steps (full order in GUIDE.md):")
    print("  1. python3 assemble-efi.py   # fill the 3 missing kexts into EFI/OC/Kexts/")
    print("  2. Fill in your own SMBIOS (MacBookPro16,1; ROM = YT6801 MAC).")
    print("  3. Format a 16 GB+ USB as FAT32 (GUID), copy EFI/ and")
    print(f"     {out_dir / 'com.apple.recovery.boot'} to the USB root.")
    print("  4. USB test boot. Recovery needs MT7922 Wi-Fi for network;")
    print("     YT6801 wired does not work until macOS is installed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
