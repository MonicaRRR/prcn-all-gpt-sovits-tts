#!/usr/bin/env python3
"""1-Click Google Colab Uploader: sync ALL trained characters from Google Drive
(/content/drive/MyDrive/prcn_gsv_all) directly to GitHub Releases at datacenter speed!

Usage inside Google Colab:
    from google.colab import drive
    drive.mount('/content/drive')
    !GITHUB_TOKEN="ghp_your_token_here" python3 upload_from_colab.py \
        --drive-root /content/drive/MyDrive/prcn_gsv_all \
        --repo MonicaRRR/prcn-all-gpt-sovits-tts \
        --tag weights-v1
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import tempfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile

EPOCH_RE = re.compile(r"[_-]e(\d+)")
UNIT_RE = re.compile(r"^(\d{4})_")


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def rank_w(p: Path) -> tuple[int, float]:
    m = EPOCH_RE.search(p.stem)
    return (int(m.group(1)) if m else 0, p.stat().st_mtime)


def prefix_of(filename: str, suffix: str) -> str:
    stem = nfc(filename[: -len(suffix)])
    return re.sub(r"(?:_e\d+_s\d+|-e\d+)$", "", stem)


def ascii_asset_name(slug: str) -> str:
    m = UNIT_RE.match(slug)
    if m:
        return f"prcn_{m.group(1)}.zip"
    clean = re.sub(r"[^A-Za-z0-9_.-]+", "_", slug).strip("_")
    return f"prcn_{clean}.zip"


def gh_api(token: str, url: str, method: str = "GET", data: bytes | None = None, content_type: str = "application/json") -> dict:
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "Content-Type": content_type,
            "User-Agent": "prcn-colab-uploader",
        },
    )
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_or_create_release(token: str, repo: str, tag: str) -> dict:
    try:
        return gh_api(token, f"https://api.github.com/repos/{repo}/releases/tags/{urllib.parse.quote(tag)}")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        body = json.dumps(
            {
                "tag_name": tag,
                "name": f"Princess Connect! GPT-SoVITS v2 Weights ({tag})",
                "body": "Trained Princess Connect! Re:Dive character GPT-SoVITS v2 weights + emotion reference pools.",
                "draft": False,
                "prerelease": False,
            }
        ).encode("utf-8")
        return gh_api(token, f"https://api.github.com/repos/{repo}/releases", method="POST", data=body)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drive-root", type=Path, default=Path("/content/drive/MyDrive/prcn_gsv_all"))
    parser.add_argument("--repo", default="MonicaRRR/prcn-all-gpt-sovits-tts")
    parser.add_argument("--tag", default="weights-v1")
    parser.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    parser.add_argument("--force", action="store_true", help="Re-upload even if asset already exists")
    args = parser.parse_args()

    if not args.token:
        raise SystemExit("ERROR: Set GITHUB_TOKEN env var or pass --token ghp_...")

    root = args.drive_root.resolve()
    gpt_dir = root / "weights" / "GPT_weights_v2"
    s2_dir = root / "weights" / "SoVITS_weights_v2"
    ref_root = root / "reference_pool"

    gpts: dict[str, list[Path]] = {}
    for p in gpt_dir.glob("*.ckpt"):
        gpts.setdefault(prefix_of(p.name, ".ckpt"), []).append(p)
    s2s: dict[str, list[Path]] = {}
    for p in s2_dir.glob("*.pth"):
        s2s.setdefault(prefix_of(p.name, ".pth"), []).append(p)

    slugs = sorted(set(gpts) & set(s2s))
    print(f"Found {len(slugs)} complete trained characters in {root}", flush=True)

    rel = get_or_create_release(args.token, args.repo, args.tag)
    existing_assets = {a["name"]: a["id"] for a in rel.get("assets", [])}
    upload_url_base = rel["upload_url"].split("{")[0]
    print(f"Target Release: {args.repo}@{args.tag} ({len(existing_assets)} existing assets)", flush=True)

    uploaded = 0
    skipped = 0
    with tempfile.TemporaryDirectory(prefix="prcn_pack_") as td:
        td_path = Path(td)
        for i, slug in enumerate(slugs, 1):
            asset_name = ascii_asset_name(slug)
            if asset_name in existing_assets and not args.force:
                skipped += 1
                print(f"[{i:03d}/{len(slugs):03d}] SKIP (already uploaded) {slug} -> {asset_name}", flush=True)
                continue

            best_g = sorted(gpts[slug], key=rank_w)[-1]
            best_s = sorted(s2s[slug], key=rank_w)[-1]

            # Find reference_pool/<slug>
            ref_dir = None
            if ref_root.exists():
                for child in ref_root.iterdir():
                    if child.is_dir() and nfc(child.name) == nfc(slug):
                        ref_dir = child
                        break

            zip_path = td_path / asset_name
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
                zf.write(best_g, f"weights/GPT_weights_v2/{best_g.name}")
                zf.write(best_s, f"weights/SoVITS_weights_v2/{best_s.name}")
                if ref_dir and (ref_dir / "manifest.json").exists():
                    raw_man = json.loads((ref_dir / "manifest.json").read_text(encoding="utf-8"))
                    clean_man = {}
                    for emo, info in raw_man.items():
                        wp = Path(info["wav_path"])
                        if not wp.exists():
                            wp = ref_dir / wp.name
                        if wp.exists():
                            zf.write(wp, f"reference_pool/{slug}/{wp.name}")
                            clean_man[emo] = {**info, "wav_path": wp.name}
                    zf.writestr(
                        f"reference_pool/{slug}/manifest.json",
                        json.dumps(clean_man, ensure_ascii=False, indent=2),
                    )

            size_mb = zip_path.stat().st_size / (1024 * 1024)
            print(f"[{i:03d}/{len(slugs):03d}] Uploading {slug} -> {asset_name} ({size_mb:.1f} MB)...", flush=True)
            if asset_name in existing_assets and args.force:
                gh_api(
                    args.token,
                    f"https://api.github.com/repos/{args.repo}/releases/assets/{existing_assets[asset_name]}",
                    method="DELETE",
                )
            up_url = f"{upload_url_base}?name={urllib.parse.quote(asset_name)}"
            gh_api(args.token, up_url, method="POST", data=zip_path.read_bytes(), content_type="application/zip")
            zip_path.unlink(missing_ok=True)
            uploaded += 1

    print(f"\nALL DONE! Uploaded={uploaded}, Skipped={skipped}, Total={len(slugs)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
