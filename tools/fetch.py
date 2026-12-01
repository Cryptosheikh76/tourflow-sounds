#!/usr/bin/env python3
"""Downloads the free libraries listed in manifest.json into ./downloads.

    python fetch.py                 # 'safe' tier only (CC0 / public domain)
    python fetch.py --tier attribution   # safe + CC-BY
    python fetch.py --tier personal      # everything, including non-commercial
    python fetch.py --only salamander,greg-sullivan-ep
    python fetch.py --list

Needs git on the PATH. .7z archives are downloaded but not unpacked (use 7-Zip).
Writes downloads/ATTRIBUTION.md listing every credit you must ship.
Tourflow finds the libraries in this downloads folder (or the folder chosen
in the preset browser); the presets name a library id and a file inside it.
"""
import argparse, json, os, shutil, subprocess, sys, tarfile, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
m = json.load(open(os.path.join(here, "manifest.json"), encoding="utf-8"))
order = ["safe", "attribution", "personal"]
ap = argparse.ArgumentParser()
ap.add_argument("--tier", default="safe", choices=order)
ap.add_argument("--only", default="")
ap.add_argument("--list", action="store_true")
ap.add_argument("--dest", default=os.path.join(here, "downloads"))
a = ap.parse_args()
allowed = order[: order.index(a.tier) + 1]
only = [x for x in a.only.split(",") if x]
libs = [l for l in m["libraries"] if (l["id"] in only if only else l["tier"] in allowed)]
if a.list:
    for l in m["libraries"]:
        print(f"{l['id']:20s} {l['tier']:12s} {l['licence']:22s} {l['size']:28s} {', '.join(l['roles'])}")
    sys.exit(0)
os.makedirs(a.dest, exist_ok=True)
done, failed = [], []
for l in libs:
    target = os.path.join(a.dest, l["id"])
    print(f"== {l['name']} ({l['licence']}, {l['size']})")
    try:
        if l["method"] == "git":
            if os.path.isdir(os.path.join(target, ".git")):
                print("   already present")
            elif l.get("sparse"):
                # Only the folders Tourflow's presets use (the whole library is gigabytes).
                subprocess.check_call(["git", "clone", "--depth", "1", "--filter=blob:none", "--no-checkout", l["url"], target])
                subprocess.check_call(["git", "-C", target, "sparse-checkout", "set", "--no-cone"] + ["/" + x for x in l["sparse"]])
                subprocess.check_call(["git", "-C", target, "checkout"])
            else:
                subprocess.check_call(["git", "clone", "--depth", "1", l["url"], target])
            # Tourflow's SFZ mappings for libraries that ship WAV files only (make_sfz.py).
            mapped = os.path.join(here, "mappings", l["id"])
            if os.path.isdir(mapped):
                shutil.copytree(mapped, os.path.join(target, "Tourflow"), dirs_exist_ok=True)
        elif l["method"] == "url":
            os.makedirs(target, exist_ok=True)
            f = os.path.join(target, l["url"].rsplit("/", 1)[1])
            if not os.path.exists(f):
                urllib.request.urlretrieve(l["url"], f)
            if f.endswith((".tar.xz", ".tar.gz", ".tar.bz2")):
                with tarfile.open(f) as t:
                    t.extractall(target, filter="data")
            elif f.endswith(".7z"):
                print("   downloaded; unpack with 7-Zip:", f)
        else:
            print("   manual download:", l["url"])
            continue
        done.append(l)
    except Exception as e:
        failed.append((l, e))
        print("   FAILED:", e)
with open(os.path.join(a.dest, "ATTRIBUTION.md"), "w", encoding="utf-8") as fh:
    fh.write("# Third-party sample credits\n\n")
    for l in done:
        fh.write(f"- **{l['name']}**: {l.get('credit', 'no attribution required')}. Licence: {l['licence']}. Source: {l['source']}\n")
print(f"\n{len(done)} fetched, {len(failed)} failed. Credits written to {os.path.join(a.dest, 'ATTRIBUTION.md')}")
