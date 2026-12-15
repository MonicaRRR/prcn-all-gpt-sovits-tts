#!/usr/bin/env python3
"""Download trained Princess Connect! Re:Dive GPT-SoVITS v2 character packs from GitHub Releases.

Examples:
  python scripts/download_models.py                         # Download ALL available characters
  python scripts/download_models.py --only 0001 1053 9001   # Download Yuuki, Monika, and Mora only
  python scripts/download_models.py --list                  # List all characters available in Releases
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import urllib.request
import zipfile

REPO = "MonicaRRR/prcn-all-gpt-sovits-tts"
ROOT = Path(__file__).resolve().parent.parent


def fetch_json(url: str) -> dict | list:
    req = urllib.request.Request(url, headers={"User-Agent": "prcn-tts-downloader"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_release_assets(repo: str) -> dict[str, tuple[str, str]]:
    """Return asset_name -> (download_url, release_tag) across all releases."""
    releases = fetch_json(f"https://api.github.com/repos/{repo}/releases?per_page=100")
    assets: dict[str, tuple[str, str]] = {}
    for rel in releases:
        tag = rel.get("tag_name", "")
        for a in rel.get("assets", []):
            name = a.get("name", "")
            url = a.get("browser_download_url", "")
            if name.endswith(".zip") and url:
                assets[name] = (url, tag)
    return assets


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=REPO)
    parser.add_argument("--out-dir", type=Path, default=ROOT)
    parser.add_argument("--only", nargs="*", help="Filter by character slug, unit ID (e.g. 0001 1053), or asset name")
    parser.add_argument("--list", action="store_true", help="List available character packs without downloading")
    args = parser.parse_args()

    idx_path = ROOT / "models_index.json"
    index_map: dict[str, dict] = {}
    if idx_path.exists():
        for row in json.loads(idx_path.read_text(encoding="utf-8")).get("characters", []):
            index_map[row["asset_name"]] = row

    assets = collect_release_assets(args.repo)
    print(f"Found {len(assets)} character packs across GitHub Releases in {args.repo}")

    filters = [f.lower() for f in (args.only or [])]
    targets = []
    for asset_name, (url, tag) in sorted(assets.items()):
        meta = index_map.get(asset_name, {})
        slug = meta.get("slug", asset_name.removesuffix(".zip"))
        if filters and not any(f in asset_name.lower() or f in slug.lower() for f in filters):
            continue
        targets.append((asset_name, slug, tag, url))

    if args.list:
        for asset_name, slug, tag, _ in targets:
            print(f"  {slug:20s} | {asset_name:18s} | {tag}")
        return 0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = args.out_dir / ".download_cache"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for i, (asset_name, slug, tag, url) in enumerate(targets, 1):
        zip_path = tmp_dir / asset_name
        print(f"[{i}/{len(targets)}] Downloading {slug} ({asset_name}) from {tag}...", flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "prcn-tts-downloader"})
        with urllib.request.urlopen(req, timeout=300) as resp, open(zip_path, "wb") as f:
            while chunk := resp.read(1024 * 1024):
                f.write(chunk)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(args.out_dir)
        zip_path.unlink(missing_ok=True)
        print(f"  Extracted -> {args.out_dir}", flush=True)

    print(f"\nDone! Extracted {len(targets)} character models into {args.out_dir}")
    print(f"Start local API: python server/tts_server.py --gsv-dir /path/to/GPT-SoVITS --models-dir {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
