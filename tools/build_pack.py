"""Builds a packwiz pack (pack.toml, index.toml, mods/*.pw.toml) from mods.txt using the Modrinth API.
Run by GitHub Actions whenever mods.txt changes; can also be run by hand: python tools/build_pack.py"""
import hashlib, json, os, sys, urllib.parse, urllib.request

MC, LOADER, FABRIC = "1.20.1", "fabric", "0.20.1"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "hub-modpack-builder/1.0 (packwiz generator)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)

def toml_str(s): return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

def main():
    entries = []
    for raw in open(os.path.join(ROOT, "mods.txt"), encoding="utf-8"):
        line = raw.split("#", 1)[0].strip()
        if not line: continue
        parts = line.split()
        slug, side = parts[0], (parts[1] if len(parts) > 1 else "both")
        if side not in ("both", "server", "client"): sys.exit(f"mods.txt: '{line}' -> side must be both/server/client")
        entries.append((slug, side))
    mods_dir = os.path.join(ROOT, "mods")
    os.makedirs(mods_dir, exist_ok=True)
    for f in os.listdir(mods_dir):
        if f.endswith(".pw.toml"): os.remove(os.path.join(mods_dir, f))
    errors = []
    for slug, side in entries:
        q = urllib.parse.urlencode({"loaders": json.dumps([LOADER]), "game_versions": json.dumps([MC])})
        try:
            proj = get(f"https://api.modrinth.com/v2/project/{slug}")
            versions = get(f"https://api.modrinth.com/v2/project/{slug}/version?{q}")
        except Exception as e:
            errors.append(f"{slug}: Modrinth に見つからない ({e})"); continue
        rel = [v for v in versions if v["version_type"] == "release"] or versions
        if not rel: errors.append(f"{slug}: {MC} / {LOADER} 対応版がない"); continue
        v = rel[0]
        f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
        body = (f'name = {toml_str(proj["title"])}\nfilename = {toml_str(f["filename"])}\nside = {toml_str(side)}\n\n'
                f'[download]\nurl = {toml_str(f["url"])}\nhash-format = "sha1"\nhash = {toml_str(f["hashes"]["sha1"])}\n\n'
                f'[update]\n[update.modrinth]\nmod-id = {toml_str(v["project_id"])}\nversion = {toml_str(v["id"])}\n')
        open(os.path.join(mods_dir, slug + ".pw.toml"), "w", encoding="utf-8", newline="\n").write(body)
        print(f"  {slug:24s} {v['version_number']:28s} ({side})")
    if errors: sys.exit("\n".join(errors))
    files = sorted("mods/" + f for f in os.listdir(mods_dir) if f.endswith(".pw.toml"))
    idx = 'hash-format = "sha256"\n' + "".join(
        f'\n[[files]]\nfile = {toml_str(p)}\nhash = {toml_str(hashlib.sha256(open(os.path.join(ROOT, p), "rb").read()).hexdigest())}\nmetafile = true\n'
        for p in files)
    open(os.path.join(ROOT, "index.toml"), "w", encoding="utf-8", newline="\n").write(idx)
    ih = hashlib.sha256(idx.encode()).hexdigest()
    pack = (f'name = "HUB MOD鯖"\nauthor = "三田国際 コンピュータ部"\nversion = "1"\npack-format = "packwiz:1.1.0"\n\n'
            f'[index]\nfile = "index.toml"\nhash-format = "sha256"\nhash = {toml_str(ih)}\n\n'
            f'[versions]\nminecraft = {toml_str(MC)}\nfabric = {toml_str(FABRIC)}\n')
    open(os.path.join(ROOT, "pack.toml"), "w", encoding="utf-8", newline="\n").write(pack)
    print(f"pack built: {len(files)} mods")

if __name__ == "__main__":
    main()
