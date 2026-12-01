#!/usr/bin/env python3
"""Packages one free library for Tourflow's in-app downloads.

    python tools/package.py <id> --work work --out out

Fetches the library with fetch.py (only the folders Tourflow uses, and with
Tourflow's SFZ mappings installed for VSCO 2 CE and VCSL), then writes:
    out/<id>.zip          the library's files, at the top level (no git history)
    out/<id>-LICENSE.txt  the library's own licence text
    out/<id>-CREDIT.txt   the credit line, licence and source
    out/<id>.json         id, size, sha256, asset name, for Tourflow's downloads.json

Only CC0, public-domain and CC-BY libraries are packaged: anything else
(non-commercial, share-alike, unknown) is refused.
"""
import argparse, hashlib, json, os, subprocess, sys, zipfile

here = os.path.dirname(os.path.abspath(__file__))
ALLOWED = ("CC0-1.0", "Public domain", "CC-BY-3.0", "CC-BY-4.0")
LICENCE_URLS = {"CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
                "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
                "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
                "Public domain": ""}
MAX_ASSET = 2 * 1024 ** 3 - 1          # GitHub: each release file under 2 GiB


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id")
    ap.add_argument("--work", default="work")
    ap.add_argument("--out", default="out")
    a = ap.parse_args()
    manifest = json.load(open(os.path.join(here, "manifest.json"), encoding="utf-8"))
    lib = next((l for l in manifest["libraries"] if l["id"] == a.id), None)
    if lib is None:
        sys.exit(f"{a.id}: not in the manifest")
    if lib["licence"] not in ALLOWED:
        sys.exit(f"{a.id}: licence {lib['licence']} is not CC0, public domain or CC-BY; not packaged")

    subprocess.check_call([sys.executable, os.path.join(here, "fetch.py"), "--only", a.id, "--dest", a.work])
    root = os.path.join(a.work, a.id)
    os.makedirs(a.out, exist_ok=True)

    # The library's own licence text.
    licence_files = [f for f in os.listdir(root) if f.upper().startswith(("LICENSE", "LICENCE", "COPYING"))]
    licence_text = ""
    for f in licence_files:
        p = os.path.join(root, f)
        if os.path.isfile(p):
            licence_text += open(p, encoding="utf-8", errors="replace").read() + "\n"
        elif os.path.isdir(p):
            for g in sorted(os.listdir(p)):
                licence_text += open(os.path.join(p, g), encoding="utf-8", errors="replace").read() + "\n"
    if not licence_text.strip():
        licence_text = f"{lib['name']} is licensed {lib['licence']}. {LICENCE_URLS.get(lib['licence'], '')}\n(Source: {lib['source']})\n"
    open(os.path.join(a.out, f"{a.id}-LICENSE.txt"), "w", encoding="utf-8").write(licence_text)

    credit = lib.get("credit") or f"{lib['name']}: no attribution required ({lib['licence']}); listed with thanks."
    credit_text = (f"{credit}\nLicence: {lib['licence']} {LICENCE_URLS.get(lib['licence'], '')}\nSource: {lib['source']}\n"
                   f"Packaged for Tourflow from {lib['url']} without changes to the samples; Tourflow's own SFZ mappings "
                   f"(CC0) are added under Tourflow/ where the library ships WAV files only.\n")
    open(os.path.join(a.out, f"{a.id}-CREDIT.txt"), "w", encoding="utf-8").write(credit_text)

    # The archive: the library's files at the top level, without git history or packed downloads.
    zpath = os.path.join(a.out, f"{a.id}.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED, allowZip64=False) as z:
        z.writestr("CREDIT.txt", credit_text)
        for dp, dns, fns in os.walk(root):
            dns[:] = [d for d in dns if d != ".git"]
            for f in sorted(fns):
                if f.endswith((".tar.xz", ".7z", ".part")):
                    continue
                full = os.path.join(dp, f)
                z.write(full, os.path.relpath(full, root).replace(os.sep, "/"))
    size = os.path.getsize(zpath)
    if size > MAX_ASSET:
        sys.exit(f"{a.id}: {size} bytes, over GitHub's 2 GiB per file")
    h = hashlib.sha256()
    with open(zpath, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    info = {"id": a.id, "name": lib["name"], "licence": lib["licence"], "credit": lib.get("credit", ""),
            "asset": f"{a.id}.zip", "size": size, "sha256": h.hexdigest()}
    json.dump(info, open(os.path.join(a.out, f"{a.id}.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
