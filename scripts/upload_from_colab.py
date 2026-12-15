#!/usr/bin/env python3
"""High-speed multi-threaded Google Colab Uploader:
Syncs ALL trained characters from Google Drive (/content/drive/MyDrive/prcn_gsv_all)
directly to GitHub Releases at Google datacenter speed, then updates models_index.json & README.md!
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading
import time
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
    for attempt in range(1, 5):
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
        try:
            with urllib.request.urlopen(req, timeout=600) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw.strip() else {}
        except urllib.error.HTTPError as e:
            if e.code in (404, 422):
                raise
            time.sleep(3 * attempt)
        except Exception:
            if attempt == 4:
                raise
            time.sleep(3 * attempt)
    raise RuntimeError(f"GitHub API failed: {method} {url}")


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


def list_all_release_assets(token: str, repo: str, release_id: int) -> dict[str, int]:
    assets: dict[str, int] = {}
    page = 1
    while True:
        items = gh_api(
            token,
            f"https://api.github.com/repos/{repo}/releases/{release_id}/assets?per_page=100&page={page}",
        )
        if not items:
            break
        for a in items:
            assets[a["name"]] = a["id"]
        if len(items) < 100:
            break
        page += 1
    return assets


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drive-root", type=Path, default=Path("/content/drive/MyDrive/prcn_gsv_all"))
    parser.add_argument("--repo", default="MonicaRRR/prcn-all-gpt-sovits-tts")
    parser.add_argument("--tag", default="weights-v1")
    parser.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""))
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--push-readme", action="store_true", help="Also regenerate models_index.json & README.md and push to main")
    args = parser.parse_args()

    if not args.token:
        raise SystemExit("ERROR: Set GITHUB_TOKEN env var or pass --token")

    repo_dir = Path(__file__).resolve().parent.parent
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
    existing_assets = list_all_release_assets(args.token, args.repo, rel["id"])
    upload_url_base = rel["upload_url"].split("{")[0]
    print(f"Target Release: {args.repo}@{args.tag} ({len(existing_assets)} existing assets)", flush=True)

    idx_path = repo_dir / "models_index.json"
    idx_data = json.loads(idx_path.read_text(encoding="utf-8")) if idx_path.exists() else {"characters": []}
    by_asset: dict[str, dict] = {row["asset_name"]: row for row in idx_data.get("characters", [])}
    lock = threading.Lock()

    def process_one(slug: str) -> tuple[str, str, str]:
        asset_name = ascii_asset_name(slug)
        best_g = sorted(gpts[slug], key=rank_w)[-1]
        best_s = sorted(s2s[slug], key=rank_w)[-1]

        ref_dir = None
        if ref_root.exists():
            for child in ref_root.iterdir():
                if child.is_dir() and nfc(child.name) == nfc(slug):
                    ref_dir = child
                    break

        emos: list[str] = []
        clean_man: dict = {}
        ref_wavs: list[Path] = []
        if ref_dir and (ref_dir / "manifest.json").exists():
            raw_man = json.loads((ref_dir / "manifest.json").read_text(encoding="utf-8"))
            for emo, info in raw_man.items():
                wp = Path(info["wav_path"])
                if not wp.exists():
                    wp = ref_dir / wp.name
                if wp.exists():
                    ref_wavs.append(wp)
                    clean_man[emo] = {**info, "wav_path": wp.name}
            emos = sorted(clean_man.keys())

        if asset_name in existing_assets and not args.force:
            size_mb = round((best_g.stat().st_size + best_s.stat().st_size + sum(w.stat().st_size for w in ref_wavs)) / (1024 * 1024), 1)
            with lock:
                if asset_name not in by_asset:
                    by_asset[asset_name] = {
                        "slug": slug,
                        "release_tag": args.tag,
                        "asset_name": asset_name,
                        "gpt_file": best_g.name,
                        "sovits_file": best_s.name,
                        "emotions": emos,
                        "size_mb": size_mb,
                    }
            return (slug, "SKIP", asset_name)

        t0 = time.time()
        with tempfile.TemporaryDirectory(prefix="prcn_pack_") as td:
            zip_path = Path(td) / asset_name
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_STORED) as zf:
                zf.write(best_g, f"weights/GPT_weights_v2/{best_g.name}")
                zf.write(best_s, f"weights/SoVITS_weights_v2/{best_s.name}")
                if clean_man:
                    for rf in ref_wavs:
                        zf.write(rf, f"reference_pool/{slug}/{rf.name}")
                    zf.writestr(
                        f"reference_pool/{slug}/manifest.json",
                        json.dumps(clean_man, ensure_ascii=False, indent=2),
                    )
            size_mb = round(zip_path.stat().st_size / (1024 * 1024), 1)
            if asset_name in existing_assets and args.force:
                gh_api(
                    args.token,
                    f"https://api.github.com/repos/{args.repo}/releases/assets/{existing_assets[asset_name]}",
                    method="DELETE",
                )
            up_url = f"{upload_url_base}?name={urllib.parse.quote(asset_name)}"
            gh_api(args.token, up_url, method="POST", data=zip_path.read_bytes(), content_type="application/zip")

        with lock:
            by_asset[asset_name] = {
                "slug": slug,
                "release_tag": args.tag,
                "asset_name": asset_name,
                "gpt_file": best_g.name,
                "sovits_file": best_s.name,
                "emotions": emos,
                "size_mb": size_mb,
            }
        return (slug, f"OK ({size_mb}MB, {time.time() - t0:.1f}s)", asset_name)

    done = 0
    uploaded = 0
    skipped = 0
    failed = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(process_one, slug): slug for slug in slugs}
        for fut in as_completed(futs):
            slug = futs[fut]
            done += 1
            try:
                s, status, asset = fut.result()
                if status == "SKIP":
                    skipped += 1
                else:
                    uploaded += 1
                print(f"[{done:03d}/{len(slugs):03d}] {status:22s} {s} -> {asset}", flush=True)
            except Exception as e:
                failed.append((slug, str(e)))
                print(f"[{done:03d}/{len(slugs):03d}] FAIL {slug}: {e}", flush=True)

    idx_data["characters"] = sorted(by_asset.values(), key=lambda r: r["slug"])
    idx_path.write_text(json.dumps(idx_data, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run(["python3", str(repo_dir / "scripts/build_readme.py")], check=True)
    print(f"\nSUMMARY: uploaded={uploaded}, skipped={skipped}, failed={len(failed)}, total_indexed={len(by_asset)}", flush=True)

    if args.push_readme and not failed:
        subprocess.run(["git", "config", "user.name", "MonicaRRR"], cwd=str(repo_dir), check=True)
        subprocess.run(["git", "config", "user.email", "monicadeng728@gmail.com"], cwd=str(repo_dir), check=True)
        subprocess.run(["git", "add", "models_index.json", "README.md"], cwd=str(repo_dir), check=True)
        st = subprocess.run(["git", "status", "--porcelain"], cwd=str(repo_dir), capture_output=True, text=True)
        if st.stdout.strip():
            subprocess.run(
                ["git", "commit", "-m", f"Update models_index.json and README.md for all {len(by_asset)} characters"],
                cwd=str(repo_dir),
                check=True,
            )
            push_url = f"https://x-access-token:{args.token}@github.com/{args.repo}.git"
            subprocess.run(["git", "push", push_url, "HEAD:main"], cwd=str(repo_dir), check=True)
            print("Pushed updated models_index.json & README.md to main!", flush=True)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
