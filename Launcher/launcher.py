import os
import re
import sys
import io
import gzip
import hashlib
import inspect
import json
import shutil
import uuid
import zipfile
import random
import threading
import time
import subprocess
import webbrowser
from urllib.parse import unquote, urljoin, quote
import tkinter as tk
from concurrent.futures import ThreadPoolExecutor, as_completed
from tkinter import ttk, messagebox, filedialog

import minecraft_launcher_lib
import requests

try:
    from PIL import Image, ImageTk
except ImportError:      # icons are optional: pip install pillow
    Image = ImageTk = None

# ==================== PALETTE ====================
BG_MAIN   = "#0a0b0d"   # background
BG_SIDE   = "#0e0f12"   # sidebar
BG_PANEL  = "#14161a"   # central card
BG_INPUT  = "#1b1e23"   # input fields
BORDER    = "#262a31"
BLUE      = "#1a73ff"   # main accent
BLUE_DARK = "#0f4db3"
BLUE_HOT  = "#3a88ff"
TEXT_MAIN = "#e8eaed"
TEXT_DIM  = "#8a9099"
OK        = "#2ecc71"
ERR       = "#ff5252"

LOGO_B64 = "iVBORw0KGgoAAAANSUhEUgAAADwAAAAsCAYAAAA5KtvpAAACaklEQVR42u2ZvWsUURDA3+x9kYhBVE4thBSipAhYaCOC1hZ2ksrKXkSwU7EVbQT9B/woBJHYSRBSpBAiWBw5zSUcpDrPOxVzid4l7u6z9TcbdglYvcx0czPz9maZ35s3b+X058S7f8Q7qK4s4ii0f5yq0sHT7jLhyp5ZnQGinn92dTv3AT/6+nF0j9weE0s4dBG58AJFXr8+A4dUMRipVzQ5Tf3DiZqQoSRnB8gyGEUl6GfaI4SsNVS0z2e29/C5lbQlHLKU3cJVQNTrrwCCysxdBNQOk5FPHe/y+vgOu0ZBm2Z8a05y199cGnDPmX/M9Zv3xEraEg66Dwtz9uWDdDj/iExfvAz7WH0M+mjrF/StGwdyodV9dOLJOs/20Tjsw86QzL57CT1ZvIknSLJhJW0JB92HvU/5S/ydemeZ5k0ynByie6W6jwy73HE6A7Vm1nva43W1XG+ZDopZvWdYSVvCofXhoh9EM3byNim8dEu9Qs6zrlSl/oB3YEdmY6zXf19wNn99B/Hp6v2iTcJK2hIOex4uJEBRvdHinVVjkSFT51RfH+nDO/Tu3J/cfyCNt7QOWnnj9Q7X3hUraUt4TzGcZZpn7aj7SjuQovFjnGfrk3S/NoBdtsmw765Rbz/jfNt7kwtt5tyg772tpC3hwBiu7T/K+XX4TfVRfhtK9fysmJaVU7SnV2j3MRkrqbN386lq1LMK2bRw16EkVtKWcNAMeyFD5VghXPStSNt/LrFvfjnOvuz1O1ZM/m4r5v2uiM1OAsawJRy0yH9fQA+odd5ju4lpMj1oMuCrOitLuitopYBxK2lLODD5C/Tt1ofEA8caAAAAAElFTkSuQmCC"

APP_VERSION = "1.0"
UI_FONT = "Segoe UI" if sys.platform.startswith("win") else "Helvetica"
CONFIG_PATH = os.path.join(os.path.expanduser("~"), ".voidlauncher.json")
OPTIFINE_URL = "https://optifine.net"
<<<<<<< HEAD
VOID_GITHUB_URL = "https://github.com/VoidStudio-create/Void-Launcher"
VOID_SITE_URL = "https://voidstudio-create.github.io/Void-Launcher/"   # put your website address here (e.g. "https://my-site.com"); hidden while empty
=======
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
HTTP_HEADERS = {"User-Agent": "Mozilla/5.0 (VoidLauncher)"}
API_HEADERS = {"User-Agent": "VoidLauncher/1.0 (personal Minecraft launcher)"}

# ==================== VOIDSERVER (fixed modded server) ====================
# playit.gg Java tunnels use the default port 25565 (the server is found by its host name)
VOIDSERVER_HOST = "mcgraw-accelerate.tun.ply.gg"
VOIDSERVER_PORT = "25565"
VOIDSERVER_MC = "1.20.1"
VOIDSERVER_FORGE = "1.20.1-47.4.32"
# (file name, sha1, size): the launcher installs exactly these mods (sha1 None = optional, always updated)
VOIDSERVER_MODS = [
    ("create-1_20_1-6_0_8.jar", "b13d912b9247a38d66d11598c121442585a1c1e9", 19170905),
    ("create-new-age-1_2_0_forge-mc1_20_1.jar", "d84322b22219888a55ad0520150ad3ef784d208a", 1206077),
    ("embeddium-0_3_31_mc1_20_1.jar", "bb2fa8f3e493af16af9160d049f96c614a1faf2f", 1320675),
    ("jei-1_20_1-forge-15_75_0_244.jar", "b937806f542099faf1b8df9b88ab425158a55183", 6629966),
    ("mezz_config-1_20_1-forge-0_7_6.jar", "e41e9c7399c6ea24e3766f7c9f33f6e0711e2783", 386918),
    ("xaerominimap-forge-1_20_1-26_6_0.jar", "ee73886f2f5f27bf28cffa7cc8f2b9b4540df2aa", 2196194),
<<<<<<< HEAD
    ("easy_npc-forge-1_20_1-7_23_0.jar", "3bfc58d450ef5eb81964aa90d5b0f89bc9a27363", 3044261),
    ("easy_npc_config_ui-forge-1_20_1-7_23_0.jar", "cc9e241d1c9b056a4a59bf0a822b37f919437978", 992850),
    ("worldedit-mod-7_2_15.jar", "9c52765ca56f917ef8cbafc20e9a4f45c346508f", 5825402),
=======
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
    ("voidmenu.jar", None, 0),   # our own menu mod (one Join button); optional, always the latest
]
# Mods are downloaded from this GitHub folder (file names must match the list above)
VOIDSERVER_MODS_URL = "https://raw.githubusercontent.com/VoidStudio-create/Void-Launcher/main/voidserver_mods/"
VOIDSERVER_LOCAL_MODS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voidserver_mods")


def optifine_version_id(filename):
    """OptiFine_1.20.1_HD_U_I6.jar -> 1.20.1-OptiFine_HD_U_I6 (id created by the installer)."""
    parts = filename[:-4].split("_")
    return f"{parts[1]}-OptiFine_{'_'.join(parts[2:])}"


def get_total_ram_gb():
    """Total PC memory in GB (rounded down, minimum 1)."""
    try:
        if sys.platform.startswith("win"):
            import ctypes

            class MEMSTATUS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
            st = MEMSTATUS()
            st.dwLength = ctypes.sizeof(MEMSTATUS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st))
            total = st.ullTotalPhys
        elif sys.platform == "darwin":
            total = int(subprocess.check_output(["sysctl", "-n", "hw.memsize"]).strip())
        else:
            with open("/proc/meminfo") as f:
                total = int(f.readline().split()[1]) * 1024
        return max(1, int(total // (1024 ** 3)))
    except Exception:
        return 8


# ==================== MOD SOURCES (Modrinth / CurseForge / OptiFine) ====================
MODRINTH_API = "https://api.modrinth.com/v2"
CURSE_API = "https://api.curseforge.com/v1"
CURSE_LOADER = {"forge": 1, "fabric": 4}
PAGE_SIZE = 20


def fmt_count(n):
    n = int(n or 0)
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.0f}K"
    return str(n)


def short_versions(versions):
    """['1.19.2', '1.20.1', '24w14a'] -> '1.20.1, 1.19.2' (releases only, newest first)."""
    vs = {v for v in versions if re.fullmatch(r"\d+\.\d+(\.\d+)?", v)}
    vs = sorted(vs, key=lambda v: tuple(int(p) for p in v.split(".")), reverse=True)
    if not vs:
        return ""
    return ", ".join(vs[:3]) + (f" +{len(vs) - 3}" if len(vs) > 3 else "")


def fetch_optifine_map():
    """{'1.20.1 (HD_U_I6)': 'OptiFine_1.20.1_HD_U_I6.jar', ...} read from optifine.net."""
    html = requests.get(OPTIFINE_URL + "/downloads", headers=HTTP_HEADERS, timeout=15).text
    files = list(dict.fromkeys(re.findall(r"adloadx\?f=(OptiFine_[A-Za-z0-9_.\-]+?\.jar)", html)))
    result = {}
    for fn in files:
        parts = fn[:-4].split("_")
        if len(parts) >= 3:
            result[f"{parts[1]} ({'_'.join(parts[2:])})"] = fn
    return result


# ---------- sorting ----------
SORT_LABELS = {"relevance": "Best match", "popular": "Popular", "downloads": "Downloads",
               "updated": "Updated", "newest": "Newest", "name": "A–Z"}
SOURCE_SORTS = {
    "modrinth": ["relevance", "popular", "downloads", "updated", "newest", "name"],
    "curse":    ["relevance", "popular", "downloads", "updated", "newest", "name"],
    "github":   ["relevance", "popular", "updated", "name"],
}
MR_INDEX = {"relevance": "relevance", "popular": "follows", "downloads": "downloads",
            "updated": "updated", "newest": "newest", "name": "downloads"}
CF_SORT = {"relevance": 1, "popular": 2, "downloads": 6, "updated": 3, "newest": 11, "name": 4}
GH_SORT = {"popular": "stars", "updated": "updated"}


def is_desc(sort, rev):
    """Default direction: biggest / newest first, A-Z for names. `rev` flips it."""
    return rev if sort == "name" else not rev


# ---------- Modrinth (no key needed) ----------
def mr_search(query, mc, loader, offset=0, kind="mod", sort="popular", desc=True):
    facets = [[f"project_type:{ {'mod': 'mod', 'pack': 'resourcepack', 'modpack': 'modpack', 'shader': 'shader', 'datapack': 'datapack'}.get(kind, 'mod') }"]]
    if loader and kind == "mod":
        facets.append([f"categories:{loader}"])
    if mc:
        facets.append([f"versions:{mc}"])
    base = {"query": query, "facets": json.dumps(facets), "index": MR_INDEX.get(sort, "downloads")}

    def get(extra):
        r = requests.get(f"{MODRINTH_API}/search", params={**base, **extra}, headers=API_HEADERS, timeout=15)
        r.raise_for_status()
        return r.json()

    if desc or sort in ("relevance", "name"):
        hits = get({"limit": PAGE_SIZE, "offset": offset}).get("hits", [])
    else:
        # Modrinth cannot sort ascending: read the list from its end instead.
        total = get({"limit": 1}).get("total_hits", 0)
        remaining = total - offset
        hits = []
        if remaining > 0:
            n = min(PAGE_SIZE, remaining)
            hits = get({"limit": n, "offset": total - offset - n}).get("hits", [])[::-1]
    items = []
    for h in hits:
        gallery = h.get("gallery") or []
        items.append({
            "source": "modrinth", "kind": kind, "id": h["project_id"], "title": h["title"],
            "desc": h.get("description", ""), "author": h.get("author", ""),
            "downloads": h.get("downloads", 0), "icon": h.get("icon_url"),
            "image": h.get("featured_gallery") or (gallery[0] if gallery else None),
            "versions": short_versions(h.get("versions", [])),
            "cats": ", ".join(h.get("display_categories", [])[:3]),
        })
    return items


def mr_versions(project_id, mc, loader, kind="mod"):
    params = {}
    if loader and kind == "mod":
        params["loaders"] = json.dumps([loader])
    if mc:
        params["game_versions"] = json.dumps([mc])
    r = requests.get(f"{MODRINTH_API}/project/{project_id}/version", params=params,
                     headers=API_HEADERS, timeout=15)
    r.raise_for_status()
    result = []
    for v in r.json():
        if not v.get("files"):
            continue
        f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
        gv = short_versions(v.get("game_versions", []))
        lo = ", ".join(v.get("loaders", [])[:3]) if kind == "modpack" else ""
        result.append({
            "label": f"{v.get('version_number', v.get('name', '?'))}   ·   MC {gv}"
                     + (f"   ·   {lo}" if lo else "") + f"   ·   {v.get('version_type', 'release')}",
            "filename": f["filename"], "url": f["url"],
            "deps": [("modrinth", d["project_id"]) for d in v.get("dependencies", [])
                     if kind == "mod" and d.get("dependency_type") == "required" and d.get("project_id")],
        })
    return result


# ---------- CurseForge (free API key needed) ----------
def cf_headers(key):
    return {"x-api-key": key, "Accept": "application/json", "User-Agent": API_HEADERS["User-Agent"]}


def cf_raise(r):
    if r.status_code in (401, 403):
        raise RuntimeError(f"CurseForge refused the key (HTTP {r.status_code}). "
                           "Use a key from console.curseforge.com > API keys.")
    if r.status_code >= 400:
        raise RuntimeError(f"CurseForge error {r.status_code}: {r.text[:120]}")


def cf_search(key, query, mc, loader, offset=0, kind="mod", sort="popular", desc=True):
    params = {"gameId": 432, "classId": {"mod": 6, "pack": 12, "world": 17, "modpack": 4471, "shader": 6552, "datapack": 6945}.get(kind, 6), "pageSize": PAGE_SIZE, "index": offset,
              "sortField": CF_SORT.get(sort, 2), "sortOrder": "desc" if desc else "asc"}
    if query:
        params["searchFilter"] = query
    if mc:
        params["gameVersion"] = mc
    if loader and mc and kind == "mod":      # the API only accepts modLoaderType together with gameVersion
        params["modLoaderType"] = CURSE_LOADER[loader]
    r = requests.get(f"{CURSE_API}/mods/search", params=params, headers=cf_headers(key), timeout=15)
    cf_raise(r)
    items = []
    for m in r.json().get("data", []):
        logo = m.get("logo") or {}
        shots = m.get("screenshots") or []
        items.append({
            "source": "curse", "kind": kind, "id": m["id"], "title": m["name"],
            "desc": m.get("summary", ""), "author": (m.get("authors") or [{}])[0].get("name", ""),
            "downloads": m.get("downloadCount", 0), "icon": logo.get("thumbnailUrl") or logo.get("url"),
            "image": (shots[0].get("thumbnailUrl") or shots[0].get("url")) if shots else None,
            "versions": short_versions([i["gameVersion"] for i in m.get("latestFilesIndexes", [])]),
            "cats": ", ".join(c["name"] for c in m.get("categories", [])[:3]),
        })
    return items


def cf_files(key, mod_id, mc, loader, kind="mod"):
    params = {"pageSize": 50}
    if mc:
        params["gameVersion"] = mc
    if loader and mc and kind == "mod":
        params["modLoaderType"] = CURSE_LOADER[loader]
    r = requests.get(f"{CURSE_API}/mods/{mod_id}/files", params=params, headers=cf_headers(key), timeout=15)
    cf_raise(r)
    result = []
    for f in r.json().get("data", []):
        fid, name = f["id"], f["fileName"]
        url = f.get("downloadUrl") or f"https://edge.forgecdn.net/files/{fid // 1000}/{fid % 1000}/{name}"
        rel = {1: "release", 2: "beta", 3: "alpha"}.get(f.get("releaseType"), "release")
        result.append({
            "label": f"{f.get('displayName', name)}   ·   MC {short_versions(f.get('gameVersions', []))}   ·   {rel}",
            "filename": name, "url": url,
            "deps": [("curse", d["modId"]) for d in f.get("dependencies", [])
                     if kind == "mod" and d.get("relationType") == 3],
        })
    return result


# ---------- GitHub releases (no key needed, 60 requests/hour) ----------
GITHUB_API = "https://api.github.com"
GH_HEADERS = {**API_HEADERS, "Accept": "application/vnd.github+json"}


def gh_raise(r):
    if r.status_code in (403, 429):
        raise RuntimeError("GitHub rate limit reached (60 requests/hour). Try again in a few minutes.")
    if r.status_code >= 400:
        raise RuntimeError(f"GitHub error {r.status_code}")


def gh_search(query, mc, loader, offset=0, kind="mod", sort="popular", desc=True):
    if kind == "pack":
        topic = "topic:minecraft-resource-pack"
    elif kind == "world":
        topic = "topic:minecraft-map"
    elif kind == "shader":
        topic = "topic:minecraft-shader"
    elif kind == "datapack":
        topic = "topic:minecraft-datapack"
    else:
        topic = f"topic:{loader}-mod" if loader else "topic:minecraft-mod"
    params = {"q": f"{query} {topic}".strip(), "per_page": PAGE_SIZE, "page": offset // PAGE_SIZE + 1}
    if sort in GH_SORT:
        params["sort"] = GH_SORT[sort]
        params["order"] = "desc" if desc else "asc"
    r = requests.get(f"{GITHUB_API}/search/repositories", params=params, headers=GH_HEADERS, timeout=15)
    gh_raise(r)
    return [{
        "source": "github", "kind": kind, "id": h["full_name"], "title": h["name"],
        "desc": h.get("description") or "", "author": h["owner"]["login"],
        "downloads": h.get("stargazers_count", 0), "stat_icon": "★",
        "icon": h["owner"].get("avatar_url"), "image": None, "versions": "",
        "cats": ", ".join((h.get("topics") or [])[:3]),
    } for h in r.json().get("items", [])]


def gh_versions(full_name, mc, loader, kind="mod"):
    r = requests.get(f"{GITHUB_API}/repos/{full_name}/releases", params={"per_page": 30},
                     headers=GH_HEADERS, timeout=15)
    gh_raise(r)
    other = {"forge": "fabric", "fabric": "forge"}.get(loader) if kind == "mod" else None
    ext = ".jar" if kind == "mod" else ".zip"
    matching, every = [], []
    for rel in r.json():
        for a in rel.get("assets", []):
            name = a["name"]
            low = name.lower()
            if not low.endswith(ext) or any(x in low for x in ("sources", "javadoc", "-dev", "-api.jar")):
                continue
            if other and other in low:
                continue
            entry = {"label": f"{rel.get('tag_name', '?')}   ·   {name}",
                     "filename": name, "url": a["browser_download_url"], "deps": []}
            every.append(entry)
            if not mc or mc in (low + " " + rel.get("tag_name", "") + " " + (rel.get("name") or "")):
                matching.append(entry)
    # resource pack / world releases rarely mention the Minecraft version: fall back to every file
    return matching or (every if kind in ("pack", "world", "shader", "datapack") else [])


# ---------- installed mods on disk ----------
def read_mod_info(path):
    """(name, version) read from the jar's metadata, or (None, None)."""
    name = version = None
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "fabric.mod.json" in names:
                d = json.loads(z.read("fabric.mod.json").decode("utf-8", "ignore"), strict=False)
                name, version = d.get("name"), d.get("version")
            else:
                for toml in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                    if toml in names:
                        t = z.read(toml).decode("utf-8", "ignore")
                        m = re.search(r'displayName\s*=\s*"([^"]+)"', t)
                        name = m.group(1) if m else None
                        m = re.search(r'^\s*version\s*=\s*"([^"$]+)"', t, re.M)
                        version = m.group(1) if m else None
                        break
    except Exception:
        pass
    return name, (version if isinstance(version, str) else None)


def list_mods(mods_dir, cache=None):
    """Mods in a folder: enabled ones end with .jar, disabled ones with .jar.disabled."""
    cache = {} if cache is None else cache
    result = []
    if not os.path.isdir(mods_dir):
        return result
    for fn in sorted(os.listdir(mods_dir), key=str.lower):
        low = fn.lower()
        if not (low.endswith(".jar") or low.endswith(".jar.disabled")):
            continue
        path = os.path.join(mods_dir, fn)
        stamp = (fn, os.path.getmtime(path), os.path.getsize(path))
        if stamp not in cache:
            cache[stamp] = read_mod_info(path)
        name, version = cache[stamp]
        result.append({"file": fn, "enabled": low.endswith(".jar"), "size": stamp[2],
                       "name": name or re.sub(r"\.jar(\.disabled)?$", "", fn, flags=re.I), "version": version})
    return result


def set_mod_enabled(mods_dir, filename, enabled):
    """Rename file.jar <-> file.jar.disabled. Returns the new file name."""
    if enabled:
        new = filename[:-len(".disabled")] if filename.lower().endswith(".disabled") else filename
    else:
        new = filename if filename.lower().endswith(".disabled") else filename + ".disabled"
    if new != filename:
        dst = os.path.join(mods_dir, new)
        if os.path.exists(dst):
            raise RuntimeError(f"{new} already exists.")
        os.rename(os.path.join(mods_dir, filename), dst)
    return new


def fmt_size(n):
    return f"{n / 1_048_576:.1f} MB" if n >= 1_048_576 else f"{max(1, n // 1024)} KB"


# ---------- resource packs on disk ----------
def mc_text(c):
    """Text of a Minecraft JSON text component (string, list or dict)."""
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "".join(mc_text(x) for x in c)
    if isinstance(c, dict):
        return str(c.get("text", "")) + mc_text(c.get("extra", []))
    return ""


def read_pack_description(path):
    try:
        if os.path.isdir(path):
            with open(os.path.join(path, "pack.mcmeta"), "rb") as f:
                raw = f.read()
        else:
            with zipfile.ZipFile(path) as z:
                raw = z.read("pack.mcmeta")
        d = json.loads(raw.decode("utf-8-sig", "ignore"), strict=False)
        return re.sub(r"§.", "", mc_text(d.get("pack", {}).get("description", ""))).strip()
    except Exception:
        return ""


def list_packs(packs_dir, cache=None):
    """Resource packs in a folder: .zip files and unzipped folders that hold a pack.mcmeta."""
    cache = {} if cache is None else cache
    result = []
    if not os.path.isdir(packs_dir):
        return result
    for fn in sorted(os.listdir(packs_dir), key=str.lower):
        path = os.path.join(packs_dir, fn)
        is_dir = os.path.isdir(path)
        if is_dir:
            if not os.path.isfile(os.path.join(path, "pack.mcmeta")):
                continue
            size = 0
        elif fn.lower().endswith(".zip"):
            size = os.path.getsize(path)
        else:
            continue
        stamp = (fn, os.path.getmtime(path), size)
        if stamp not in cache:
            cache[stamp] = read_pack_description(path)
        result.append({"file": fn, "enabled": True, "size": size, "is_dir": is_dir,
                       "name": fn if is_dir else re.sub(r"\.zip$", "", fn, flags=re.I),
                       "version": None, "desc": cache[stamp]})
    return result


# ---------- worlds on disk ----------
def read_world_name(path):
    """LevelName stored in the world's level.dat (gzip NBT), or None."""
    try:
        with gzip.open(os.path.join(path, "level.dat"), "rb") as f:
            data = f.read(1 << 20)
        key = b"\x08\x00\x09LevelName"          # TAG_String, name length 9, "LevelName"
        i = data.find(key)
        if i < 0:
            return None
        i += len(key)
        n = int.from_bytes(data[i:i + 2], "big")
        return data[i + 2:i + 2 + n].decode("utf-8", "ignore") or None
    except Exception:
        return None


def dir_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def list_worlds(saves_dir, cache=None):
    """Worlds in a saves folder: every sub-folder that holds a level.dat."""
    cache = {} if cache is None else cache
    result = []
    if not os.path.isdir(saves_dir):
        return result
    for fn in sorted(os.listdir(saves_dir), key=str.lower):
        path = os.path.join(saves_dir, fn)
        lvl = os.path.join(path, "level.dat")
        if not os.path.isfile(lvl):
            continue
        stamp = (fn, os.path.getmtime(lvl))
        if stamp not in cache:
            cache[stamp] = (read_world_name(path) or fn, dir_size(path))
        name, size = cache[stamp]
        played = time.strftime("%Y-%m-%d %H:%M", time.localtime(stamp[1]))
        result.append({"file": fn, "enabled": True, "size": size, "is_dir": True, "name": name,
                       "version": None, "desc": f"Last played {played}"})
    return result


def list_shaders(shaders_dir, cache=None):
    """Shader packs: .zip files and unzipped folders that hold a shaders/ folder."""
    result = []
    if not os.path.isdir(shaders_dir):
        return result
    for fn in sorted(os.listdir(shaders_dir), key=str.lower):
        path = os.path.join(shaders_dir, fn)
        if os.path.isdir(path):
            if not os.path.isdir(os.path.join(path, "shaders")):
                continue
            size, is_dir = 0, True
        elif fn.lower().endswith(".zip"):
            size, is_dir = os.path.getsize(path), False
        else:
            continue
        result.append({"file": fn, "enabled": True, "size": size, "is_dir": is_dir, "version": None, "desc": "",
                       "name": fn if is_dir else re.sub(r"\.zip$", "", fn, flags=re.I)})
    return result


def world_folders(saves_dir):
    """[(display name, folder name)] of the worlds in a saves folder."""
    out = []
    if os.path.isdir(saves_dir):
        for fn in sorted(os.listdir(saves_dir), key=str.lower):
            p = os.path.join(saves_dir, fn)
            if os.path.isfile(os.path.join(p, "level.dat")):
                out.append((read_world_name(p) or fn, fn))
    return out


def install_world_zip(zip_path, saves_dir, fallback_name="World"):
    """Unzip a world into saves/<name>. The zip may hold the world at its root or inside a folder."""
    os.makedirs(saves_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if not n.startswith("__MACOSX/")]
        levels = [n for n in names if n.split("/")[-1] == "level.dat"]
        if not levels:
            raise RuntimeError("This zip does not contain a Minecraft world (no level.dat found).")
        level = min(levels, key=lambda n: n.count("/"))
        prefix = level[:-len("level.dat")]           # "" or "MyWorld/"
        base = prefix.rstrip("/").split("/")[-1] if prefix else fallback_name
        base = re.sub(r'[<>:"/\\|?*]', "_", base).strip(" .") or "World"
        folder, n = base, 2
        while os.path.exists(os.path.join(saves_dir, folder)):
            folder = f"{base} ({n})"
            n += 1
        dest = os.path.join(saves_dir, folder)
        root_abs = os.path.realpath(dest)
        try:
            for info in z.infolist():
                name = info.filename
                if name.startswith("__MACOSX/") or not name.startswith(prefix):
                    continue
                rel = name[len(prefix):]
                if not rel:
                    continue
                target = os.path.realpath(os.path.join(dest, rel))
                if target != root_abs and not target.startswith(root_abs + os.sep):
                    continue                          # never write outside the world folder
                if info.is_dir():
                    os.makedirs(target, exist_ok=True)
                else:
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with z.open(info) as s, open(target, "wb") as out:
                        shutil.copyfileobj(s, out)
        except Exception:
            shutil.rmtree(dest, ignore_errors=True)
            raise
    return folder


def install_world(ver, saves_dir, status):
    """Download a world zip and unzip it into the saves folder. Returns the folder name."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    tmp = os.path.join(CACHE_DIR, f"world_{uuid.uuid4().hex}.zip")
    try:
        status(f"Downloading {ver['filename']}…")
        download_file(ver["url"], tmp)
        status("Extracting the world…")
        return install_world_zip(tmp, saves_dir, os.path.splitext(ver["filename"])[0])
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def read_entry_icon(kind, path):
    """Icon bytes found inside a mod jar or a resource pack (zip or folder), or None."""
    try:
        if os.path.isdir(path):
            p = os.path.join(path, "icon.png" if kind == "world" else "pack.png")
            if os.path.isfile(p):
                with open(p, "rb") as f:
                    return f.read()
            return None
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            cand = []
            if kind == "pack":
                cand.append("pack.png")
            else:
                if "fabric.mod.json" in names:
                    d = json.loads(z.read("fabric.mod.json").decode("utf-8", "ignore"), strict=False)
                    ic = d.get("icon")
                    if isinstance(ic, dict) and ic:
                        ic = ic[max(ic, key=lambda k: int(k) if str(k).isdigit() else 0)]
                    if isinstance(ic, str):
                        cand.append(ic.lstrip("/"))
                for toml in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                    if toml in names:
                        m = re.search(r'logoFile\s*=\s*"([^"]+)"', z.read(toml).decode("utf-8", "ignore"))
                        if m:
                            cand.append(m.group(1).lstrip("/"))
            for c in cand:
                if c in names:
                    return z.read(c)
    except Exception:
        pass
    return None


# ---------- images (downloaded once, then kept in a small cache folder) ----------
CACHE_DIR = os.path.join(os.path.expanduser("~"), ".voidlauncher_cache")


def fetch_image_bytes(url):
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, hashlib.sha1(url.encode()).hexdigest())
    if os.path.isfile(path):
        with open(path, "rb") as f:
            return f.read()
    r = requests.get(url, headers=API_HEADERS, timeout=10)
    r.raise_for_status()
    data = r.content
    if len(data) < 5_000_000:
        try:
            with open(path, "wb") as f:
                f.write(data)
        except OSError:
            pass
    return data


def render_pil(data, w, h, cover=False, pixel=False):
    """PIL image from raw bytes: fitted in w x h, or cropped to fill it when cover=True."""
    res = Image.NEAREST if pixel else getattr(Image, "Resampling", Image).LANCZOS
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    if cover:
        scale = max(w / img.width, h / img.height)
        nw, nh = max(w, round(img.width * scale)), max(h, round(img.height * scale))
        img = img.resize((nw, nh), res)
        left, top = (nw - w) // 2, (nh - h) // 2
        return img.crop((left, top, left + w, top + h))
    return img.resize((max(1, round(img.width * min(w / img.width, h / img.height))),
                       max(1, round(img.height * min(w / img.width, h / img.height)))), res)


# ---------- download (+ required dependencies) ----------
def download_file(url, dest):
    tmp = dest + ".part"
    with requests.get(url, headers=API_HEADERS, stream=True, timeout=30) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(65536):
                f.write(chunk)
    if not zipfile.is_zipfile(tmp):
        os.remove(tmp)
        raise RuntimeError("The downloaded file is not valid.")
    os.replace(tmp, dest)


def install_chain(source, ver, dest_dir, loader, mc, key, seen, status, depth=0, kind="mod"):
    """Download one file and its required dependencies. Returns the new file names."""
    os.makedirs(dest_dir, exist_ok=True)
    done = []
    dest = os.path.join(dest_dir, ver["filename"])
    if not os.path.exists(dest):
        status(f"Downloading {ver['filename']}…")
        download_file(ver["url"], dest)
        done.append(ver["filename"])
    if depth < 3 and kind == "mod":
        for dep_source, dep_id in ver["deps"]:
            if (dep_source, dep_id) in seen:
                continue
            seen.add((dep_source, dep_id))
            versions = (mr_versions(dep_id, mc, loader) if dep_source == "modrinth"
                        else cf_files(key, dep_id, mc, loader))
            if versions:
                done += install_chain(dep_source, versions[0], dest_dir, loader, mc, key, seen, status, depth + 1)
    return done


# ---------- modpacks (.mrpack from Modrinth, .zip from CurseForge) ----------
MODPACK_DB = os.path.join(os.path.expanduser("~"), ".voidlauncher_modpacks.json")


def load_modpack_db():
    try:
        with open(MODPACK_DB, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_modpack_db(db):
    try:
        with open(MODPACK_DB, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=1)
    except OSError:
        pass


def safe_join(base, rel):
    """Path of `rel` inside `base`; refuses anything that would land outside it."""
    base_abs = os.path.realpath(base)
    target = os.path.realpath(os.path.join(base_abs, rel))
    if target != base_abs and not target.startswith(base_abs + os.sep):
        raise RuntimeError(f"Unsafe path in the modpack: {rel}")
    return target


def read_modpack(path):
    """Describe a modpack file: type, name, Minecraft version, loader."""
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        if "modrinth.index.json" in names:
            idx = json.loads(z.read("modrinth.index.json").decode("utf-8-sig"))
            dep = idx.get("dependencies", {})
            loader = next((v for k, v in (("fabric-loader", "fabric"), ("forge", "forge"),
                                          ("neoforge", "neoforge"), ("quilt-loader", "quilt")) if k in dep), None)
            return {"type": "mrpack", "name": idx.get("name"), "mc": dep.get("minecraft"),
                    "loader": loader, "index": idx}
        if "manifest.json" in names:
            m = json.loads(z.read("manifest.json").decode("utf-8-sig"))
            loaders = m.get("minecraft", {}).get("modLoaders", [])
            lid = next((l.get("id", "") for l in loaders if l.get("primary")), loaders[0].get("id", "") if loaders else "")
            return {"type": "curse", "name": m.get("name"), "mc": m.get("minecraft", {}).get("version"),
                    "loader": lid.split("-")[0] if lid else None, "manifest": m,
                    "overrides": m.get("overrides") or "overrides"}
    raise RuntimeError("This file is not a modpack (no modrinth.index.json or manifest.json inside).")


def cf_manifest_jobs(key, manifest):
    """[(relative path, [urls], sha1)] for a CurseForge manifest + number of files CurseForge no longer has."""
    ids = [f["fileID"] for f in manifest.get("files", []) if f.get("required", True)]
    jobs = []
    for i in range(0, len(ids), 100):
        r = requests.post(f"{CURSE_API}/mods/files", json={"fileIds": ids[i:i + 100]},
                          headers=cf_headers(key), timeout=30)
        cf_raise(r)
        for f in r.json().get("data", []):
            fid, name = f["id"], f["fileName"]
            url = f.get("downloadUrl") or f"https://edge.forgecdn.net/files/{fid // 1000}/{fid % 1000}/{name}"
            folder = "resourcepacks" if name.lower().endswith(".zip") else "mods"
            jobs.append((f"{folder}/{name}", [url], None))
    return jobs, max(0, len(ids) - len(jobs))


def fetch_to(inst, rel, urls, sha1):
    target = safe_join(inst, rel)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    tmp = target + ".part"
    last = None
    for url in urls:
        try:
            h = hashlib.sha1()
            with requests.get(url, headers=API_HEADERS, stream=True, timeout=30) as r:
                r.raise_for_status()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(65536):
                        f.write(chunk)
                        h.update(chunk)
            if sha1 and h.hexdigest().lower() != sha1.lower():
                raise RuntimeError("checksum mismatch")
            os.replace(tmp, target)
            return rel
        except Exception as exc:
            last = exc
            if os.path.exists(tmp):
                os.remove(tmp)
    raise RuntimeError(f"Could not download {rel}: {last}")


def install_modpack(pack_path, key, instance_dir_fn, status, fallback_name="Modpack"):
    """Install a modpack into the Forge/Fabric version folder it needs. Returns a summary dict."""
    info = read_modpack(pack_path)
    loader, mc = info["loader"], info["mc"]
    if loader not in ("forge", "fabric"):
        raise RuntimeError(f"{(loader or 'This').capitalize()} modpacks are not supported (Forge and Fabric only).")
    if not mc:
        raise RuntimeError("The modpack does not say which Minecraft version it needs.")
    name = info.get("name") or fallback_name
    inst = instance_dir_fn(loader, mc)
    os.makedirs(inst, exist_ok=True)
    missing = 0
    created, rels = [], []
    with zipfile.ZipFile(pack_path) as z:
        if info["type"] == "mrpack":
            jobs = [(f["path"], f.get("downloads", []), (f.get("hashes") or {}).get("sha1"))
                    for f in info["index"].get("files", [])
                    if (f.get("env") or {}).get("client") != "unsupported"]
            prefixes = ("overrides/", "client-overrides/")
        else:
            if not key:
                raise RuntimeError("CurseForge modpacks need your CurseForge API key (see the Mods tab).")
            status("Reading the CurseForge file list…")
            jobs, missing = cf_manifest_jobs(key, info["manifest"])
            prefixes = (info["overrides"].strip("/") + "/",)
        try:
            futs = []
            with ThreadPoolExecutor(max_workers=8) as pool:
                for rel, urls, sha1 in jobs:
                    target = safe_join(inst, rel)
                    if not os.path.exists(target):
                        created.append(target)
                    futs.append(pool.submit(fetch_to, inst, rel, urls, sha1))
                done = 0
                try:
                    for fut in as_completed(futs):
                        rels.append(fut.result())
                        done += 1
                        status(f"Downloading mods {done}/{len(futs)}…")
                except Exception:
                    for fut in futs:
                        fut.cancel()
                    raise
            status("Copying the pack's settings…")
            for prefix in prefixes:
                for zi in z.infolist():
                    if not zi.filename.startswith(prefix) or zi.is_dir():
                        continue
                    rel = zi.filename[len(prefix):]
                    target = safe_join(inst, rel)
                    if not os.path.exists(target):
                        created.append(target)
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with z.open(zi) as s, open(target, "wb") as out:
                        shutil.copyfileobj(s, out)
                    rels.append(rel)
        except Exception:
            for p in created:
                for q in (p, p + ".part"):
                    if os.path.isfile(q):
                        try:
                            os.remove(q)
                        except OSError:
                            pass
            raise
    rels = sorted(set(rels))
    db = [r for r in load_modpack_db() if not (r.get("name") == name and r.get("dir") == inst)]
    db.append({"name": name, "loader": loader, "mc": mc, "dir": inst, "files": rels,
               "time": time.strftime("%Y-%m-%d")})
    save_modpack_db(db)
    return {"name": name, "loader": loader, "mc": mc, "count": len(rels), "missing": missing}


def uninstall_modpack(rec):
    """Delete the files a modpack added, then forget it. Worlds and other mods are left alone."""
    base = rec["dir"]
    base_abs = os.path.realpath(base)
    for rel in rec.get("files", []):
        try:
            p = safe_join(base, rel)
        except RuntimeError:
            continue
        if os.path.isfile(p):
            os.remove(p)
            d = os.path.dirname(p)
            while d.startswith(base_abs + os.sep):      # remove folders that became empty
                try:
                    os.rmdir(d)
                except OSError:
                    break
                d = os.path.dirname(d)
    save_modpack_db([r for r in load_modpack_db()
                     if not (r.get("name") == rec.get("name") and r.get("dir") == rec.get("dir"))])


def download_modpack(ver, status):
    os.makedirs(CACHE_DIR, exist_ok=True)
    tmp = os.path.join(CACHE_DIR, f"pack_{uuid.uuid4().hex}.zip")
    status(f"Downloading {ver['filename']}…")
    download_file(ver["url"], tmp)
    return tmp


# ==================== PIXEL FONT (Minecraft style) ====================
# Each glyph is a pixel grid: the title is drawn with rectangles,
# so no font needs to be installed.
GLYPHS = {
    "V": ["X...X", "X...X", "X...X", "X...X", "X...X", ".X.X.", "..X.."],
    "o": [".....", ".....", ".XXX.", "X...X", "X...X", "X...X", ".XXX."],
    "i": [".X.", "...", ".X.", ".X.", ".X.", ".X.", ".X."],
    "d": ["....X", "....X", ".XXXX", "X...X", "X...X", "X...X", ".XXXX"],
    "L": ["X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"],
    "a": [".....", ".....", ".XXX.", "....X", ".XXXX", "X...X", ".XXXX"],
    "u": [".....", ".....", "X...X", "X...X", "X...X", "X...X", ".XXXX"],
    "n": [".....", ".....", "XXXX.", "X...X", "X...X", "X...X", "X...X"],
    "c": [".....", ".....", ".XXXX", "X....", "X....", "X....", ".XXXX"],
    "h": ["X....", "X....", "XXXX.", "X...X", "X...X", "X...X", "X...X"],
    "e": [".....", ".....", ".XXX.", "X...X", "XXXXX", "X....", ".XXXX"],
    "r": [".....", ".....", "X.XXX", "XX...", "X....", "X....", "X...."],
    "P": ["XXXX.", "X...X", "X...X", "XXXX.", "X....", "X....", "X...."],
    "l": ["X", "X", "X", "X", "X", "X", "X"],
    "y": [".....", ".....", "X...X", "X...X", ".XXXX", "....X", "XXXX."],
    "J": ["....X", "....X", "....X", "....X", "....X", "X...X", ".XXX."],
<<<<<<< HEAD
    "S": [".XXXX", "X....", "X....", ".XXX.", "....X", "....X", "XXXX."],
    "v": [".....", ".....", "X...X", "X...X", "X...X", ".X.X.", "..X.."],
=======
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
}


def pixel_width(text, scale):
    return sum(len(GLYPHS[c][0]) + 1 for c in text) * scale - scale


def draw_pixel_text(canvas, x, y, text, scale, color, shadow, tag):
    """Draw `text` from (x, y) (top-left corner). Returns the width."""
    cx = x
    off = max(1, scale // 2)
    for ch in text:
        g = GLYPHS[ch]
        for ry, row in enumerate(g):
            for rx, cell in enumerate(row):
                if cell == "X":
                    px, py = cx + rx * scale, y + ry * scale
                    if shadow:
                        canvas.create_rectangle(px + off, py + off, px + scale + off, py + scale + off,
                                                fill=shadow, outline="", tags=tag)
        for ry, row in enumerate(g):
            for rx, cell in enumerate(row):
                if cell == "X":
                    px, py = cx + rx * scale, y + ry * scale
                    canvas.create_rectangle(px, py, px + scale, py + scale,
                                            fill=color, outline="", tags=tag)
        cx += (len(g[0]) + 1) * scale
    return cx - x - scale


def draw_runs_centered(canvas, cx, y, runs, scale, tag):
    """runs = [(text, color, shadow), ...] centered around cx."""
    total = sum(pixel_width(t, scale) for t, _, _ in runs) + scale * (len(runs) - 1)
    x = cx - total // 2
    for text, color, shadow in runs:
        w = draw_pixel_text(canvas, x, y, text, scale, color, shadow, tag)
        x += w + scale * 2


# ==================== CUSTOM WIDGETS ====================
# ==================== VOIDSERVER: automatic mod install ====================
def _sha1_file(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_voidserver_mods(mods_dir, local_dir, mods=None, base_url=None,
                          on_status=lambda s: None, on_progress=lambda r: None):
    """Make mods_dir contain every mod of the manifest. For each one: already there and identical -> skip;
    found in `local_dir` (matched by SHA-1) -> copy; otherwise download it from the GitHub folder base_url."""
    mods = VOIDSERVER_MODS if mods is None else mods
    base_url = (VOIDSERVER_MODS_URL if base_url is None else base_url).rstrip("/") + "/"
    os.makedirs(mods_dir, exist_ok=True)
    local = {}
    if os.path.isdir(local_dir):
        for fn in os.listdir(local_dir):
            if fn.lower().endswith(".jar"):
                local[_sha1_file(os.path.join(local_dir, fn))] = os.path.join(local_dir, fn)
    for i, (name, sha1, size) in enumerate(mods):
        on_status(f"Downloading mods {i + 1}/{len(mods)}: {name}")
        on_progress(i / len(mods))
        dest = os.path.join(mods_dir, name)
        if sha1 is None:     # optional mod (menu): refresh it, keep the old copy if GitHub is unreachable
            tmp = dest + ".part"
            try:
                with requests.get(base_url + quote(name), headers=HTTP_HEADERS, stream=True, timeout=30) as dl:
                    dl.raise_for_status()
                    with open(tmp, "wb") as out:
                        for chunk in dl.iter_content(65536):
                            out.write(chunk)
                os.replace(tmp, dest)
            except Exception:
                if os.path.exists(tmp):
                    os.remove(tmp)
            continue
        if os.path.isfile(dest) and os.path.getsize(dest) == size and _sha1_file(dest) == sha1:
            continue
        if sha1 in local:
            shutil.copyfile(local[sha1], dest)
            continue
        tmp = dest + ".part"
        try:
            with requests.get(base_url + quote(name), headers=HTTP_HEADERS, stream=True, timeout=30) as dl:
                dl.raise_for_status()
                with open(tmp, "wb") as out:
                    for chunk in dl.iter_content(65536):
                        out.write(chunk)
            if _sha1_file(tmp) != sha1:
                raise RuntimeError("the file on GitHub is not the expected version")
            os.replace(tmp, dest)
        except Exception as exc:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise RuntimeError(f"Could not download {name} from GitHub ({exc}).")
    on_progress(1)


class PixelButton(tk.Canvas):
<<<<<<< HEAD
    def __init__(self, parent, command, width=340, height=62, label="Play"):
        self.label_text = label
=======
    def __init__(self, parent, command, width=340, height=62):
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
        super().__init__(parent, width=width, height=height, bg=BG_MAIN,
                         highlightthickness=0, cursor="hand2")
        self.w, self.h, self.command = width, height, command
        self.hover = False
        self.pressed = False
        self.disabled = False
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False, pressed=False))
        self.bind("<ButtonPress-1>", lambda e: self._set(pressed=True))
        self.bind("<ButtonRelease-1>", self._release)
        self.draw()

    def _set(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)
        self.draw()

    def _release(self, _):
        was = self.pressed
        self._set(pressed=False)
        if was and not self.disabled:
            self.command()

    def set_disabled(self, value):
        self.disabled = value
        self.config(cursor="arrow" if value else "hand2")
        self.draw()

    def draw(self):
        self.delete("all")
        if self.disabled:
            face, edge, label = BORDER, "#1a1c21", TEXT_DIM
        else:
            face = BLUE_HOT if self.hover else BLUE
            edge, label = BLUE_DARK, "#ffffff"
        depth = 3 if self.pressed else 6
        top = 3 if self.pressed else 0
        self.create_rectangle(0, top + 4, self.w, self.h, fill=edge, outline="")
        self.create_rectangle(0, top, self.w, self.h - depth, fill=face, outline="")
        # top highlight
        self.create_rectangle(0, top, self.w, top + 2, fill="#ffffff" if not self.disabled else face,
                              outline="", stipple="gray25")
        cy = top + (self.h - depth) // 2
        scale = 4
<<<<<<< HEAD
        tw = pixel_width(self.label_text, scale)
        total = 22 + 18 + tw
        x0 = (self.w - total) // 2
        self.create_polygon(x0, cy - 11, x0, cy + 11, x0 + 20, cy, fill=label, outline="")
        draw_pixel_text(self, x0 + 40, cy - 14, self.label_text, scale, label,
=======
        tw = pixel_width("Play", scale)
        total = 22 + 18 + tw
        x0 = (self.w - total) // 2
        self.create_polygon(x0, cy - 11, x0, cy + 11, x0 + 20, cy, fill=label, outline="")
        draw_pixel_text(self, x0 + 40, cy - 14, "Play", scale, label,
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
                        None if self.disabled else BLUE_DARK, "label")


class NavItem(tk.Frame):
    def __init__(self, parent, icon, text, command):
        super().__init__(parent, bg=BG_SIDE, cursor="hand2")
        self.command = command
        self.bar = tk.Frame(self, bg=BG_SIDE, width=3)
        self.bar.pack(side=tk.LEFT, fill=tk.Y)
        self.icon = tk.Label(self, text=icon, bg=BG_SIDE, fg=TEXT_DIM,
                             font=("Segoe UI Symbol", 15), width=3)
        self.icon.pack(side=tk.LEFT, pady=14)
        self.text = tk.Label(self, text=text, bg=BG_SIDE, fg=TEXT_DIM, font=(UI_FONT, 12), anchor="w")
        self.text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.active = False
        for w in (self, self.icon, self.text, self.bar):
            w.bind("<Button-1>", lambda e: self.command())
            w.bind("<Enter>", lambda e: self._paint(True))
            w.bind("<Leave>", lambda e: self._paint(False))

    def _paint(self, hover):
        bg = "#15171b" if (hover or self.active) else BG_SIDE
        fg = TEXT_MAIN if (hover or self.active) else TEXT_DIM
        for w in (self, self.icon, self.text):
            w.config(bg=bg)
        self.icon.config(fg=BLUE if self.active else fg)
        self.text.config(fg=fg)
        self.bar.config(bg=BLUE if self.active else bg)

    def set_active(self, value):
        self.active = value
        self._paint(False)


def draw_user(canvas, x, y):
    canvas.create_oval(x + 12, y + 4, x + 28, y + 20, fill=TEXT_DIM, outline="")
    canvas.create_oval(x + 6, y + 23, x + 34, y + 47, fill=TEXT_DIM, outline="")
    canvas.create_rectangle(x, y + 40, x + 40, y + 50, fill=BG_PANEL, outline="")


# ==================== MODS / RESOURCE PACKS TABS ====================
def flat_button(parent, text, command, primary=False):
    return tk.Button(parent, text=text, command=command, relief="flat", bd=0, padx=18, pady=8,
                     cursor="hand2", bg=BLUE if primary else BG_INPUT, fg="#ffffff" if primary else TEXT_MAIN,
                     activebackground=BLUE_HOT if primary else BORDER, activeforeground="#ffffff",
                     font=(UI_FONT, 10, "bold" if primary else "normal"))


KIND_INFO = {
    "mod": {
        "title": "Mods", "noun": "mods", "installed_btn": "Installed mods",
        "filetypes": [("Minecraft mods", "*.jar")],
        # sites without a public API: opened in the browser, then use "Import file…"
        "sites": [("Planet Minecraft", "https://www.planetminecraft.com/mods/"),
                  ("9Minecraft", "https://www.9minecraft.net/category/mods/")],
    },
    "pack": {
        "title": "Resource Packs", "noun": "resource packs", "installed_btn": "Installed packs",
        "filetypes": [("Resource packs", "*.zip")],
        "sites": [("Planet Minecraft", "https://www.planetminecraft.com/texture-packs/"),
                  ("9Minecraft", "https://www.9minecraft.net/category/texture-packs/")],
    },
    "world": {
        "title": "Worlds", "noun": "worlds", "installed_btn": "Installed worlds",
        "filetypes": [("Minecraft worlds", "*.zip")],
        "sources": ("curse", "github"),         # Modrinth has no worlds
        "default_source": "curse",
        "sites": [("Planet Minecraft", "https://www.planetminecraft.com/projects/"),
                  ("9Minecraft", "https://www.9minecraft.net/category/maps/")],
    },
    "modpack": {
        "title": "Modpacks", "noun": "modpacks", "installed_btn": "Installed modpacks",
        "filetypes": [("Modpacks (.mrpack, .zip)", "*.mrpack *.zip")],
        "sources": ("modrinth", "curse"),
        "sites": [("Modrinth website", "https://modrinth.com/modpacks"),
                  ("CurseForge website", "https://www.curseforge.com/minecraft/modpacks")],
    },
    "shader": {
        "title": "Shaders", "noun": "shaders", "installed_btn": "Installed shaders",
        "filetypes": [("Shader packs", "*.zip")],
        "sites": [("Planet Minecraft", "https://www.planetminecraft.com/shaders/"),
                  ("9Minecraft", "https://www.9minecraft.net/category/shaders/")],
    },
    "datapack": {
        "title": "Data Packs", "noun": "data packs", "installed_btn": "Installed data packs",
        "filetypes": [("Data packs", "*.zip")],
        "sites": [("Modrinth website", "https://modrinth.com/datapacks"),
                  ("Planet Minecraft", "https://www.planetminecraft.com/data-packs/")],
    },
}


class ContentPage(tk.Frame):
    """Browse, sort and add mods (kind='mod') or resource packs (kind='pack')."""

    def __init__(self, parent, app, kind="mod"):
        super().__init__(parent, bg=BG_MAIN)
        self.app, self.kind = app, kind
        self.info = KIND_INFO[kind]
        self.source = self.info.get("default_source", "modrinth")
        self.sort = None          # None = automatic: best match when searching, popular otherwise
        self.rev = False
        self.req = 0
        self.offset = 0
        self.items = []
        self.last_target = None
        self.pool = ThreadPoolExecutor(max_workers=6)
        self.photos = []
        self.more_btn = None
        self.datapack_world = None      # world folder chosen in the Add dialog

        head = tk.Frame(self, bg=BG_MAIN)
        head.pack(fill=tk.X, padx=40, pady=(32, 0))
        tk.Label(head, text=self.info["title"], bg=BG_MAIN, fg=TEXT_MAIN, font=(UI_FONT, 22, "bold")).pack(side=tk.LEFT)
        flat_button(head, "Open folder", self.open_folder).pack(side=tk.RIGHT)
        flat_button(head, self.info["installed_btn"], self.open_installed, primary=True).pack(side=tk.RIGHT, padx=(0, 8))
        if kind in ("world", "modpack", "datapack"):
            flat_button(head, "Add file" if kind == "modpack" else "Add zip", self.import_files,
                        primary=True).pack(side=tk.RIGHT, padx=(0, 8))

        line = tk.Frame(self, bg=BG_MAIN)
        line.pack(fill=tk.X, padx=40, pady=(6, 0))
        self.target_lbl = tk.Label(line, bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="w")
        self.target_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        menu_btn = tk.Menubutton(line, text="Other sites ▾", relief="flat", bd=0, padx=10, pady=3, cursor="hand2",
                                 bg=BG_MAIN, fg=BLUE, activebackground=BG_MAIN, activeforeground=BLUE_HOT,
                                 font=(UI_FONT, 10))
        menu = tk.Menu(menu_btn, tearoff=0, bg=BG_INPUT, fg=TEXT_MAIN, activebackground=BLUE,
                       activeforeground="#ffffff", bd=0, font=(UI_FONT, 10))
        for name, url in self.info["sites"]:
            menu.add_command(label=f"{name} (opens the browser)", command=lambda u=url: webbrowser.open(u))
        menu_btn.config(menu=menu)
        menu_btn.pack(side=tk.RIGHT)
        imp = tk.Label(line, text="Import file…", bg=BG_MAIN, fg=BLUE, cursor="hand2", font=(UI_FONT, 10))
        imp.pack(side=tk.RIGHT, padx=(0, 6))
        imp.bind("<Button-1>", lambda e: self.import_files())

        bar = tk.Frame(self, bg=BG_MAIN)
        bar.pack(fill=tk.X, padx=40, pady=(14, 8))
        self.src_btns = {}
        labels = {"modrinth": "Modrinth", "curse": "CurseForge", "github": "GitHub"}
        for key in self.info.get("sources", tuple(labels)):
            label = labels[key]
            b = tk.Label(bar, text=label, padx=16, pady=8, cursor="hand2", font=(UI_FONT, 10, "bold"))
            b.pack(side=tk.LEFT, padx=(0, 4))
            b.bind("<Button-1>", lambda e, k=key: self.set_source(k))
            self.src_btns[key] = b
        flat_button(bar, "Search", self.search, primary=True).pack(side=tk.RIGHT)
        self.entry = tk.Entry(bar, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=BLUE, relief="flat",
                              font=(UI_FONT, 11), highlightthickness=1, highlightbackground=BORDER,
                              highlightcolor=BLUE)
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(12, 8), ipady=7)
        self.entry.bind("<Return>", lambda e: self.search())

        sort_row = tk.Frame(self, bg=BG_MAIN)
        sort_row.pack(fill=tk.X, padx=40, pady=(0, 10))
        tk.Label(sort_row, text="Sort by", bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10)).pack(side=tk.LEFT, padx=(0, 10))
        self.dir_btn = tk.Label(sort_row, padx=12, pady=5, cursor="hand2", bg=BG_INPUT, fg=TEXT_MAIN,
                                font=(UI_FONT, 9, "bold"))
        self.dir_btn.bind("<Button-1>", lambda e: self.toggle_direction())
        self.sort_btns = {}
        for key, label in SORT_LABELS.items():
            b = tk.Label(sort_row, text=label, padx=10, pady=5, cursor="hand2", font=(UI_FONT, 9, "bold"))
            b.bind("<Button-1>", lambda e, k=key: self.set_sort(k))
            self.sort_btns[key] = b
        self.paint_sources()
        self.paint_sort(self.eff_sort())

        self.pil_bar = tk.Frame(self, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        if Image is None:
            self.pil_lbl = tk.Label(self.pil_bar, bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10),
                                    text="Images need the Pillow library.")
            self.pil_lbl.pack(side=tk.LEFT, padx=14, pady=8)
            self.pil_btn = flat_button(self.pil_bar, "Install Pillow", self.install_pillow, primary=True)
            self.pil_btn.pack(side=tk.RIGHT, padx=10, pady=6)
            self.pil_bar.pack(fill=tk.X, padx=40, pady=(0, 8))

        wrap = tk.Frame(self, bg=BG_MAIN)
        wrap.pack(fill=tk.BOTH, expand=True, padx=(40, 24))
        self.canvas = tk.Canvas(wrap, bg=BG_MAIN, highlightthickness=0)
        sb = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview, style="Void.Vertical.TScrollbar")
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.inner = tk.Frame(self.canvas, bg=BG_MAIN)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win, width=e.width))
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(seq, self._wheel, add="+")

        self.status = tk.Label(self, bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="w")
        self.status.pack(fill=tk.X, padx=40, pady=(6, 14))

    # ---------- helpers ----------
    def _wheel(self, e):
        try:
            if not self.winfo_ismapped() or self.winfo_toplevel() is not e.widget.winfo_toplevel():
                return
        except (tk.TclError, AttributeError):
            return
        step = -1 if (getattr(e, "num", 0) == 4 or e.delta > 0) else 1
        self.canvas.yview_scroll(step * 3, "units")

    def set_status(self, text, color=TEXT_DIM):
        self.status.config(text=text, fg=color)

    def paint_sources(self):
        for k, b in self.src_btns.items():
            on = k == self.source
            b.config(bg=BLUE if on else BG_INPUT, fg="#ffffff" if on else TEXT_DIM)

    def set_source(self, key):
        self.source = key
        self.paint_sources()
        self.search()

    # ---------- sorting ----------
    def eff_sort(self, query=None):
        q = self.entry.get().strip() if query is None else query
        s = self.sort or ("relevance" if q else "popular")
        return s if s in SOURCE_SORTS[self.source] else "popular"

    def dir_text(self, sort):
        desc = is_desc(sort, self.rev)
        if sort == "name":
            return "A → Z" if not desc else "Z → A"
        if sort in ("updated", "newest"):
            return "Newest first" if desc else "Oldest first"
        return "Most → Least" if desc else "Least → Most"

    def paint_sort(self, active):
        for b in self.sort_btns.values():
            b.pack_forget()
        for k in SOURCE_SORTS[self.source]:
            b = self.sort_btns[k]
            on = k == active
            b.config(bg=BLUE if on else BG_INPUT, fg="#ffffff" if on else TEXT_DIM)
            b.pack(side=tk.LEFT, padx=(0, 4))
        self.dir_btn.pack_forget()
        if active != "relevance":
            self.dir_btn.config(text=self.dir_text(active))
            self.dir_btn.pack(side=tk.RIGHT)

    def set_sort(self, key):
        self.sort = key
        self.rev = False
        self.search()

    def toggle_direction(self):
        self.rev = not self.rev
        self.search()

    # ---------- folders / files ----------
    def target_dir(self):
        loader, mc = self.app.mod_target()
        if self.kind == "pack":
            return self.app.packs_dir()
        if self.kind == "world":
            return self.app.saves_dir()
        if self.kind == "datapack":
            if not self.datapack_world:
                return None
            return os.path.join(self.app.saves_dir(), self.datapack_world, "datapacks")
        if self.kind == "shader":
            return self.app.shaders_dir()
        if self.kind == "modpack":
            return os.path.join(self.app.mc_dir, "instances")
        return self.app.mods_dir(loader, mc) if (loader and mc) else None

    def open_installed(self):
        (InstalledModpacksDialog if self.kind == "modpack" else InstalledDialog)(self)

    def open_folder(self):
        path = self.target_dir() or self.app.mc_dir
        os.makedirs(path, exist_ok=True)
        self.app.open_path(path)

    def _copy_datapacks(self, paths, world):
        dest = os.path.join(self.app.saves_dir(), world, "datapacks")
        os.makedirs(dest, exist_ok=True)
        copied = 0
        for p in paths:
            try:
                shutil.copy2(p, os.path.join(dest, os.path.basename(p)))
                copied += 1
            except OSError as exc:
                messagebox.showerror("Import", f"Could not copy {os.path.basename(p)}:\n{exc}")
        if copied:
            self.set_status(f"{copied} data pack{'s' if copied > 1 else ''} added. "
                            "Type /reload in the game or reopen the world.", OK)

    def import_files(self):
        if self.kind == "datapack":
            worlds = world_folders(self.app.saves_dir())
            if not worlds:
                messagebox.showinfo("Import", "No world found yet. Create one in the game or add one in the Worlds tab first.")
                return
            paths = filedialog.askopenfilenames(parent=self, title="Add data packs", filetypes=self.info["filetypes"])
            if paths:
                WorldPickDialog(self, worlds, lambda w: self._copy_datapacks(paths, w))
            return
        if self.kind == "modpack":
            paths = filedialog.askopenfilenames(parent=self, title="Add a modpack",
                                                filetypes=self.info["filetypes"])
            for p in paths:
                base = os.path.splitext(os.path.basename(p))[0]
                self.run_modpack(base, lambda st, p=p: (p, False), base)
            return
        dest = self.target_dir()
        if not dest:
            messagebox.showinfo("Import", "Pick Forge or Fabric and a version on Home first.")
            return
        paths = filedialog.askopenfilenames(parent=self, title=f"Import {self.info['noun']}",
                                            filetypes=self.info["filetypes"])
        if not paths:
            return
        os.makedirs(dest, exist_ok=True)
        copied = 0
        for p in paths:
            try:
                if self.kind == "world":
                    install_world_zip(p, dest, os.path.splitext(os.path.basename(p))[0])
                else:
                    shutil.copy2(p, os.path.join(dest, os.path.basename(p)))
                copied += 1
            except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
                messagebox.showerror("Import", f"Could not copy {os.path.basename(p)}:\n{exc}")
        if copied:
            self.set_status(f"{copied} file{'s' if copied > 1 else ''} imported", OK)

    def install_pillow(self):
        self.pil_btn.config(state="disabled", text="Installing…")

        def work():
            try:
                flags = 0x08000000 if sys.platform.startswith("win") else 0
                subprocess.run([sys.executable, "-m", "pip", "install", "pillow"], check=True,
                               capture_output=True, timeout=300, creationflags=flags)
                ok = True
            except Exception:
                ok = False
            self.after(0, lambda: self._pillow_done(ok))
        threading.Thread(target=work, daemon=True).start()

    def _pillow_done(self, ok):
        if ok:
            self.pil_lbl.config(text="Pillow installed. Restart VoidLauncher to see the images.", fg=OK)
            self.pil_btn.pack_forget()
        else:
            self.pil_lbl.config(text="Install failed. Run  pip install pillow  in a terminal.", fg=ERR)
            self.pil_btn.config(state="normal", text="Retry")

    def clear_list(self, keep_scroll=False):
        pos = self.canvas.yview()[0]
        for w in self.inner.winfo_children():
            w.destroy()
        self.photos.clear()
        self.more_btn = None
        self.canvas.yview_moveto(pos if keep_scroll else 0)

    # ---------- listing ----------
    def refresh(self):
        loader, mc = self.app.mod_target()
        if self.kind == "pack":
            self.target_lbl.config(text=f"Adding to: {self.app.packs_dir()}")
            loader = None
        elif self.kind == "world":
            self.target_lbl.config(text=f"Adding to: {self.app.saves_dir()}")
            loader = None
        elif self.kind == "datapack":
            self.target_lbl.config(text=f"Adding to a world of: {self.app.saves_dir()}")
            loader = None
        elif self.kind == "shader":
            self.target_lbl.config(text=f"Adding to: {self.app.shaders_dir()}   (needs Iris on Fabric, or OptiFine)")
            loader = None
        elif self.kind == "modpack":
            self.target_lbl.config(text="Each modpack goes into the Forge or Fabric folder of its own Minecraft version.")
            loader = mc = None
        elif loader and mc:
            self.target_lbl.config(text=f"Adding to: {loader.capitalize()} {mc}")
        else:
            self.target_lbl.config(text="Pick Forge or Fabric and a version on Home to add mods.")
        target = (loader, mc, self.source, self.app.cf_key())
        if target != self.last_target:
            self.last_target = target
            self.search()

    def search(self, more=False):
        if not more:
            self.offset = 0
            self.items = []
            self.clear_list()
        self.req += 1
        rid = self.req
        query = self.entry.get().strip()
        loader, mc = self.app.mod_target()
        if self.kind != "mod":
            loader = None
        if self.kind == "modpack":
            mc = None
        sort = self.eff_sort(query)
        desc = is_desc(sort, self.rev)
        self.paint_sort(sort)
        self.set_status(f"Loading {self.info['noun']}…", BLUE)
        threading.Thread(target=self._search_worker,
                         args=(rid, query, loader, mc, self.offset, self.source, sort, desc), daemon=True).start()

    def _search_worker(self, rid, query, loader, mc, offset, source, sort, desc):
        kind = self.kind
        try:
            if source == "modrinth":
                items = mr_search(query, mc, loader, offset, kind, sort, desc)
            elif source == "github":
                items = gh_search(query, mc, loader, offset, kind, sort, desc)
            else:
                key = self.app.cf_key()
                if not key:
                    self.after(0, lambda: self._need_key(rid))
                    return
                items = cf_search(key, query, mc, loader, offset, kind, sort, desc)
            self.after(0, lambda: self._show(rid, items, offset, query, sort, desc))
        except Exception as exc:
            self.after(0, lambda e=exc: self.set_status(f"Error: {e}", ERR))

    def _need_key(self, rid):
        if rid != self.req:
            return
        self.clear_list()
        self.set_status("")
        box = tk.Frame(self.inner, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        box.pack(fill=tk.X, pady=6)
        tk.Label(box, text="CurseForge needs a free API key", bg=BG_PANEL, fg=TEXT_MAIN,
                 font=(UI_FONT, 12, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(box, justify="left", bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10),
                 text="Create one at console.curseforge.com (API keys), then paste it here.\n"
                      "It stays on your PC, in your launcher settings.").pack(anchor="w", padx=20)
        link = tk.Label(box, text="Open console.curseforge.com", bg=BG_PANEL, fg=BLUE, cursor="hand2",
                        font=(UI_FONT, 10, "underline"))
        link.pack(anchor="w", padx=20, pady=(6, 0))
        link.bind("<Button-1>", lambda e: webbrowser.open("https://console.curseforge.com/"))
        line = tk.Frame(box, bg=BG_PANEL)
        line.pack(fill=tk.X, padx=20, pady=16)
        key_entry = tk.Entry(line, textvariable=self.app.cf_var, show="•", bg=BG_INPUT, fg=TEXT_MAIN,
                             insertbackground=BLUE, relief="flat", font=(UI_FONT, 11),
                             highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLUE)
        key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=7)
        flat_button(line, "Save key", self._save_key, primary=True).pack(side=tk.LEFT, padx=(8, 0))
        show = tk.BooleanVar(value=False)
        tk.Checkbutton(box, text="Show the key", variable=show, bg=BG_PANEL, fg=TEXT_DIM,
                       selectcolor=BG_INPUT, activebackground=BG_PANEL, activeforeground=TEXT_MAIN,
                       highlightthickness=0, bd=0, font=(UI_FONT, 9),
                       command=lambda: key_entry.config(show="" if show.get() else "•")
                       ).pack(anchor="w", padx=18, pady=(0, 14))

    def _save_key(self):
        self.app.save_config()
        key = self.app.cf_key()
        if not key:
            return
        self.set_status("Testing the key…", BLUE)

        def work():
            try:
                r = requests.get(f"{CURSE_API}/games/432", headers=cf_headers(key), timeout=15)
                cf_raise(r)
                self.after(0, self.search)
            except Exception as exc:
                self.after(0, lambda e=exc: self.set_status(str(e), ERR))
        threading.Thread(target=work, daemon=True).start()

    def _show(self, rid, items, offset, query, sort, desc):
        if rid != self.req:
            return
        if self.kind == "mod" and offset == 0 and (not query or "optifine" in query.lower()):
            self.items.append({"source": "optifine", "kind": "optifine", "id": "optifine", "title": "OptiFine",
                               "desc": "Performance boost, shaders and HD textures. Official download from optifine.net.",
                               "author": "sp614x", "downloads": 0, "icon": None, "image": None, "versions": "",
                               "cats": "optimization, shaders"})
        self.items.extend(items)
        client_sorted = sort == "name"
        if client_sorted:       # the API cannot sort every source by name: sort what is loaded
            self.items.sort(key=lambda i: i["title"].lower(), reverse=desc)
            self.clear_list(keep_scroll=offset > 0)
            new = self.items
        else:
            new = ([i for i in self.items if i["kind"] == "optifine"] if offset == 0 else []) + items
        for it in new:
            self.add_row(it)
        self.offset = offset + len(items)
        if self.more_btn:
            self.more_btn.destroy()
            self.more_btn = None
        if len(items) >= PAGE_SIZE:
            self.more_btn = flat_button(self.inner, "Load more", lambda: self.search(more=True))
            self.more_btn.pack(pady=14)
        if not items and offset == 0:
            self.set_status(f"No {self.info['noun']} found for this search.", TEXT_DIM)
        else:
            note = "   ·   A–Z sorts the items loaded so far" if client_sorted and self.source != "curse" else ""
            self.set_status(f"{self.offset} {self.info['noun']} loaded{note}")

    def add_row(self, item):
        pack = self.kind != "mod"
        shot = pack and Image is not None and item.get("image")
        row = tk.Frame(self.inner, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        row.pack(fill=tk.X, pady=5, padx=(0, 8))
        row.columnconfigure(1, weight=1)
        icon = tk.Canvas(row, width=64, height=64, bg=BG_PANEL, highlightthickness=0)
        icon.grid(row=0, column=0, rowspan=3, padx=14, pady=12)
        icon.create_rectangle(2, 2, 62, 62, fill="#1f2229", outline=BORDER)
        icon.create_text(32, 32, text=item["title"][:1].upper(), fill=BLUE, font=(UI_FONT, 20, "bold"))
        if item.get("icon") and Image is not None:
            self.pool.submit(self._image_worker, item["icon"], icon, 60, 60, False, False)

        tk.Label(row, text=item["title"], bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 12, "bold"),
                 anchor="w").grid(row=0, column=1, sticky="sw", pady=(12, 0))
        tk.Label(row, text=item["desc"], bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="w",
                 justify="left", wraplength=300 if shot else 420).grid(row=1, column=1, sticky="w", pady=(2, 0))
        meta = [f"{item.get('stat_icon', '⬇')} {fmt_count(item['downloads'])}"] if item["downloads"] else []
        if item["author"]:
            meta.append(f"by {item['author']}")
        if item["versions"]:
            meta.append(item["versions"])
        if item["cats"]:
            meta.append(item["cats"])
        tk.Label(row, text="   ·   ".join(meta), bg=BG_PANEL, fg="#5d6470", font=(UI_FONT, 9),
                 anchor="w", justify="left", wraplength=300 if shot else 420
                 ).grid(row=2, column=1, sticky="w", pady=(4, 12))
        col = 2
        if shot:
            pic = tk.Canvas(row, width=160, height=90, bg="#1f2229", highlightthickness=1,
                            highlightbackground=BORDER)
            pic.grid(row=0, column=col, rowspan=3, padx=(8, 0), pady=10)
            self.pool.submit(self._image_worker, item["image"], pic, 160, 90, True, False)
            col += 1
        flat_button(row, "Add", lambda it=item: self.on_add(it), primary=True).grid(
            row=0, column=col, rowspan=3, padx=18)

    def _image_worker(self, url, canvas, w, h, cover, pixel):
        try:
            img = render_pil(fetch_image_bytes(url), w, h, cover, pixel)
            self.after(0, lambda: self._set_image(canvas, img, w, h))
        except Exception:
            pass

    def _set_image(self, canvas, img, w, h):
        try:
            if not canvas.winfo_exists():
                return
            photo = ImageTk.PhotoImage(img)
            canvas.delete("all")
            canvas.create_image(int(canvas.cget("width")) // 2, int(canvas.cget("height")) // 2, image=photo)
            self.photos.append(photo)
        except tk.TclError:
            pass

    # ---------- adding ----------
    def on_add(self, item):
        loader, mc = self.app.mod_target()
        if item["kind"] == "optifine":
            if loader == "fabric":
                messagebox.showinfo("OptiFine", "OptiFine does not work with Fabric.\n"
                                    "Sodium + Iris give the same result, so I searched for Sodium.")
                self.entry.delete(0, tk.END)
                self.entry.insert(0, "Sodium")
                self.search()
                return
            OptiFineDialog(self, loader, mc)
            return
        if self.kind == "mod" and (not loader or not mc):
            messagebox.showinfo("Add mod", "Pick Forge or Fabric and a version on Home first.")
            return
        if self.kind == "modpack":
            loader = mc = None
        if self.kind == "datapack" and not world_folders(self.app.saves_dir()):
            messagebox.showinfo("Add data pack", "No world found in this version's saves folder yet.\n"
                                "Create one in the game or add one in the Worlds tab first.")
            return
        AddDialog(self, item, loader, mc)

    def run_modpack(self, title, fetch, fallback_name):
        """fetch(status) -> (path of a modpack file, is_temporary). Installs it in a background thread."""
        key = self.app.cf_key()
        self.set_status(f"Adding {title}…", BLUE)

        def st(t):
            self.after(0, lambda: self.set_status(t, BLUE))

        def work():
            try:
                path, temp = fetch(st)
                try:
                    res = install_modpack(path, key, self.app.instance_dir, st, fallback_name)
                finally:
                    if temp and os.path.exists(path):
                        os.remove(path)
                text = (f"{res['name']} added ({res['count']} files). On Home pick "
                        f"{res['loader'].capitalize()} {res['mc']}, then Play.")
                if res["missing"]:
                    text += f" {res['missing']} file(s) are no longer on CurseForge and were skipped."
                self.after(0, lambda: self.set_status(text, OK))
            except Exception as exc:
                self.after(0, lambda e=exc: self.set_status(f"Error: {e}", ERR))
        threading.Thread(target=work, daemon=True).start()

    def install(self, item, ver, loader, mc):
        if self.kind == "modpack":
            self.run_modpack(item["title"], lambda st: (download_modpack(ver, st), True), item["title"])
            return
        dest = self.target_dir()
        key = self.app.cf_key()
        kind = self.kind
        self.set_status(f"Adding {item['title']}…", BLUE)

        def work():
            try:
                if kind == "world":
                    folder = install_world(ver, dest, lambda t: self.after(0, lambda: self.set_status(t, BLUE)))
                    self.after(0, lambda: self.set_status(
                        f"{item['title']} added as \"{folder}\". Find it in Singleplayer.", OK))
                    return
                done = install_chain(item["source"], ver, dest, loader, mc, key,
                                     {(item["source"], item["id"])},
                                     lambda t: self.after(0, lambda: self.set_status(t, BLUE)), kind=kind)
                extra = max(0, len(done) - 1)
                text = f"{item['title']} added" + (f" (+{extra} required mod{'s' if extra > 1 else ''})" if extra else "")
                if kind == "pack":
                    text += ". Enable it in the game: Options > Resource Packs."
                elif kind == "shader":
                    text += ". Enable it in the game: Options > Video Settings > Shader Packs."
                elif kind == "datapack":
                    text += ". Type /reload in the game or reopen the world."
                if not done:
                    text = f"{item['title']} is already installed"
                self.after(0, lambda: self.set_status(text, OK))
            except Exception as exc:
                self.after(0, lambda e=exc: self.set_status(f"Error: {e}", ERR))
        threading.Thread(target=work, daemon=True).start()

    def install_optifine(self, loader, mc, filename):
        app = self.app
        self.set_status("Downloading OptiFine…", BLUE)

        def ui(delay, fn):
            self.after(delay, fn)

        def work():
            try:
                if loader == "forge" and mc:
                    jar = app._download_optifine(filename, ui)
                    dest_dir = app.mods_dir(loader, mc)
                    os.makedirs(dest_dir, exist_ok=True)
                    shutil.move(jar, os.path.join(dest_dir, filename))
                    text = "OptiFine added to your Forge mods. It needs a compatible Forge version (see optifine.net)."
                else:
                    cb = {"setStatus": lambda s: ui(0, lambda: self.set_status(s, BLUE))}
                    app._install_optifine(filename[:-4].split("_")[1], filename, cb, ui)
                    text = "OptiFine installed. Pick Loader: OptiFine on Home, then Play."
                self.after(0, lambda: self.set_status(text, OK))
            except Exception as exc:
                self.after(0, lambda e=exc: self.set_status(f"Error: {e}", ERR))
        threading.Thread(target=work, daemon=True).start()


class ScrollList(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG_MAIN)
        self.canvas = tk.Canvas(self, bg=BG_MAIN, highlightthickness=0)
        sb = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview, style="Void.Vertical.TScrollbar")
        self.canvas.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.inner = tk.Frame(self.canvas, bg=BG_MAIN)
        win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(win, width=e.width))
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(seq, self._wheel, add="+")

    def _wheel(self, e):
        try:
            if not self.winfo_ismapped() or self.winfo_toplevel() is not e.widget.winfo_toplevel():
                return
            step = -1 if (getattr(e, "num", 0) == 4 or e.delta > 0) else 1
            self.canvas.yview_scroll(step * 3, "units")
        except (tk.TclError, AttributeError):
            pass

    def clear(self):
        for w in self.inner.winfo_children():
            w.destroy()
        self.canvas.yview_moveto(0)


class InstalledDialog(tk.Toplevel):
    """Installed mods (enable / disable / uninstall) or resource packs (uninstall), per version."""

    def __init__(self, page):
        super().__init__(page)
        self.page, self.app, self.kind = page, page.app, page.kind
        self.info = page.info
        self.title(self.info["installed_btn"])
        self.configure(bg=BG_MAIN)
        self.geometry("820x620")
        self.minsize(660, 440)
        self.transient(page.winfo_toplevel())
        self.cache = {}
        self.entries = []
        self.dirs = {}
        self.photos = []

        head = tk.Frame(self, bg=BG_MAIN)
        head.pack(fill=tk.X, padx=28, pady=(24, 0))
        tk.Label(head, text=self.info["installed_btn"], bg=BG_MAIN, fg=TEXT_MAIN,
                 font=(UI_FONT, 18, "bold")).pack(side=tk.LEFT)
        flat_button(head, "Open folder", self.open_folder).pack(side=tk.RIGHT)
        flat_button(head, "Refresh", self.reload).pack(side=tk.RIGHT, padx=8)

        bar = tk.Frame(self, bg=BG_MAIN)
        bar.pack(fill=tk.X, padx=28, pady=(16, 6))
        tk.Label(bar, text="Version", bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10)).pack(side=tk.LEFT)
        self.inst_var = tk.StringVar()
        self.combo = ttk.Combobox(bar, textvariable=self.inst_var, state="readonly", width=44 if page.kind == "datapack" else 24,
                                  style="Void.TCombobox", font=(UI_FONT, 11))
        self.combo.pack(side=tk.LEFT, padx=(10, 14))
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.load())
        self.filter_var = tk.StringVar()
        self.filter_var.trace_add("write", lambda *a: self.render())
        tk.Entry(bar, textvariable=self.filter_var, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=BLUE,
                 relief="flat", font=(UI_FONT, 11), highlightthickness=1, highlightbackground=BORDER,
                 highlightcolor=BLUE).pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)

        self.summary = tk.Label(self, bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="w")
        self.summary.pack(fill=tk.X, padx=28, pady=(6, 6))

        self.list = ScrollList(self)
        self.list.pack(fill=tk.BOTH, expand=True, padx=(28, 16))

        foot = tk.Frame(self, bg=BG_MAIN)
        foot.pack(fill=tk.X, padx=28, pady=16)
        if self.kind == "mod":
            flat_button(foot, "Enable all", lambda: self.set_all(True)).pack(side=tk.LEFT)
            flat_button(foot, "Disable all", lambda: self.set_all(False)).pack(side=tk.LEFT, padx=8)
            hint = "Tick = enabled. Untick = the game ignores the mod."
        elif self.kind == "datapack":
            hint = "Applies to that world only. Type /reload in the game or reopen the world."
        elif self.kind == "shader":
            hint = "Pick the shader in the game: Options > Video Settings > Shader Packs."
        elif self.kind == "world":
            hint = "Worlds show up in Singleplayer. Uninstalling deletes the world for good."
        else:
            hint = "Enable and order your packs in the game: Options > Resource Packs."
        tk.Label(foot, text=hint, bg=BG_MAIN, fg="#5d6470", font=(UI_FONT, 9)).pack(side=tk.RIGHT)

        self.reload(first=True)

    # ---------- data ----------
    def list_dir(self, d):
        if self.kind == "mod":
            return list_mods(d, self.cache)
        return {"world": list_worlds, "shader": list_shaders}.get(self.kind, list_packs)(d, self.cache)

    def scan_datapacks(self):
        """One entry per world that already has data packs: 'World name · Fabric 1.20.1 (n)'."""
        dirs = {}
        roots = [("Vanilla / OptiFine", os.path.join(self.app.mc_dir, "saves"))]
        inst = os.path.join(self.app.mc_dir, "instances")
        if os.path.isdir(inst):
            for d in sorted(os.listdir(inst)):
                loader, _, mc = d.partition("-")
                if mc:
                    roots.append((f"{loader.capitalize()} {mc}", os.path.join(inst, d, "saves")))
        for label, saves in roots:
            for name, folder in world_folders(saves):
                dp = os.path.join(saves, folder, "datapacks")
                n = len(list_packs(dp, self.cache))
                if n:
                    dirs[f"{name} · {label}   ({n})"] = dp
        return dirs

    def scan(self):
        if self.kind == "datapack":
            return self.scan_datapacks()
        base = os.path.join(self.app.mc_dir, "instances")
        sub = {"mod": "mods", "pack": "resourcepacks", "world": "saves", "shader": "shaderpacks"}[self.kind]
        dirs = {}
        if self.kind != "mod":      # Vanilla and OptiFine use the main game folder
            root = os.path.join(self.app.mc_dir, sub)
            dirs[f"Vanilla / OptiFine   ({len(self.list_dir(root))})"] = root
        if os.path.isdir(base):
            for d in sorted(os.listdir(base)):
                loader, _, mc = d.partition("-")
                folder = os.path.join(base, d, sub)
                if mc and os.path.isdir(folder):
                    dirs[f"{loader.capitalize()} {mc}   ({len(self.list_dir(folder))})"] = folder
        return dirs

    def reload(self, first=False):
        self.dirs = self.scan()
        labels = list(self.dirs)
        self.combo.config(values=labels)
        if not labels:
            self.inst_var.set("")
            self.entries = []
            self.list.clear()
            self.summary.config(text=f"No {self.info['noun']} installed yet. Add some from the {self.info['title']} tab.")
            return
        current = self.inst_var.get()
        wanted = current.split("   (")[0] if current else ""
        if not wanted:
            loader, mc = self.app.mod_target()
            if loader and mc:
                wanted = f"{loader.capitalize()} {mc}"
            elif self.kind != "mod":
                wanted = "Vanilla / OptiFine"
        pick = next((l for l in labels if wanted and l.startswith(wanted + "   (")), labels[0])
        self.inst_var.set(pick)
        self.load()

    def mods_dir(self):
        return self.dirs.get(self.inst_var.get())

    def load(self):
        d = self.mods_dir()
        self.entries = self.list_dir(d) if d else []
        self.render()

    def open_folder(self):
        d = self.mods_dir()
        if d:
            os.makedirs(d, exist_ok=True)
            self.app.open_path(d)

    # ---------- display ----------
    def update_summary(self):
        if self.kind != "mod":
            self.summary.config(text=f"{len(self.entries)} {self.info['noun']}")
            return
        off = sum(1 for e in self.entries if not e["enabled"])
        self.summary.config(text=f"{len(self.entries)} mods   ·   {len(self.entries) - off} enabled   ·   {off} disabled")

    def render(self):
        self.list.clear()
        self.photos.clear()
        q = self.filter_var.get().strip().lower()
        for ent in self.entries:
            if q and q not in ent["name"].lower() and q not in ent["file"].lower():
                continue
            self.add_row(ent)
        self.update_summary()

    def paint(self, ent):
        on = ent["enabled"]
        ent["_title"].config(fg=TEXT_MAIN if on else TEXT_DIM)
        size = fmt_size(ent["size"]) if (ent["size"] or not ent.get("is_dir")) else "folder"
        sub = f"{ent['file']}   ·   {size}" + ("" if on else "   ·   disabled")
        if ent.get("desc"):
            sub = f"{ent['desc'][:90]}\n{sub}"
        ent["_sub"].config(text=sub)

    def add_row(self, ent):
        f = tk.Frame(self.list.inner, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        f.pack(fill=tk.X, pady=4, padx=(0, 8))
        f.columnconfigure(2, weight=1)
        if self.kind == "mod":
            var = tk.BooleanVar(value=ent["enabled"])
            tk.Checkbutton(f, variable=var, command=lambda: self.toggle(ent, var), bg=BG_PANEL,
                           activebackground=BG_PANEL, fg=TEXT_MAIN, activeforeground=TEXT_MAIN,
                           selectcolor=BG_INPUT, highlightthickness=0, bd=0, cursor="hand2"
                           ).grid(row=0, column=0, rowspan=2, padx=(14, 0), pady=10)
        icon = tk.Canvas(f, width=48, height=48, bg=BG_PANEL, highlightthickness=0)
        icon.grid(row=0, column=1, rowspan=2, padx=(10, 12), pady=8)
        icon.create_rectangle(1, 1, 47, 47, fill="#1f2229", outline=BORDER)
        icon.create_text(24, 24, text=ent["name"][:1].upper(), fill=BLUE, font=(UI_FONT, 16, "bold"))
        if Image is not None and self.kind != "shader":
            self.page.pool.submit(self._icon_worker, os.path.join(self.mods_dir(), ent["file"]), icon)
        title = ent["name"] + (f"   {ent['version']}" if ent["version"] else "")
        ent["_title"] = tk.Label(f, text=title, bg=BG_PANEL, font=(UI_FONT, 11, "bold"), anchor="w")
        ent["_title"].grid(row=0, column=2, sticky="sw", pady=(10, 0))
        ent["_sub"] = tk.Label(f, bg=BG_PANEL, fg="#5d6470", font=(UI_FONT, 9), anchor="w", justify="left")
        ent["_sub"].grid(row=1, column=2, sticky="nw", pady=(2, 10))
        flat_button(f, "Uninstall", lambda: self.remove(ent)).grid(row=0, column=3, rowspan=2, padx=14)
        ent["_frame"] = f
        self.paint(ent)

    def _icon_worker(self, path, canvas):
        try:
            data = read_entry_icon("pack" if self.kind == "datapack" else self.kind, path)
            if not data:
                return
            img = render_pil(data, 44, 44, pixel=self.kind != "mod")
            self.after(0, lambda: self._set_icon(canvas, img))
        except Exception:
            pass

    def _set_icon(self, canvas, img):
        try:
            if not canvas.winfo_exists():
                return
            photo = ImageTk.PhotoImage(img)
            canvas.delete("all")
            canvas.create_image(24, 24, image=photo)
            self.photos.append(photo)
        except tk.TclError:
            pass

    # ---------- actions ----------
    def toggle(self, ent, var):
        try:
            ent["file"] = set_mod_enabled(self.mods_dir(), ent["file"], var.get())
            ent["enabled"] = var.get()
        except (OSError, RuntimeError) as exc:
            var.set(ent["enabled"])
            messagebox.showerror("Error", f"Could not change {ent['file']}:\n{exc}\n\nIs the game still running?")
        self.paint(ent)
        self.update_summary()

    def remove(self, ent):
        extra = {"mod": "Mods that depend on it are not removed automatically.",
                 "world": "The whole world is deleted: map, builds, inventories. This cannot be undone."
                 }.get(self.kind, "")
        if not messagebox.askyesno("Uninstall", f"Delete {ent['name']}?\n\n{ent['file']}\n\n{extra}", parent=self):
            return
        path = os.path.join(self.mods_dir(), ent["file"])
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        except OSError as exc:
            messagebox.showerror("Error", f"Could not delete {ent['file']}:\n{exc}\n\nIs the game still running?")
            return
        self.entries.remove(ent)
        ent["_frame"].destroy()
        self.update_summary()

    def set_all(self, enabled):
        d = self.mods_dir()
        if not d:
            return
        for ent in self.entries:
            try:
                ent["file"] = set_mod_enabled(d, ent["file"], enabled)
                ent["enabled"] = enabled
            except (OSError, RuntimeError):
                pass
        self.render()


class InstalledModpacksDialog(tk.Toplevel):
    """Modpacks installed by the launcher. Uninstall removes only the files the pack added."""

    def __init__(self, page):
        super().__init__(page)
        self.page, self.app = page, page.app
        self.title("Installed modpacks")
        self.configure(bg=BG_MAIN)
        self.geometry("760x520")
        self.minsize(600, 380)
        self.transient(page.winfo_toplevel())
        head = tk.Frame(self, bg=BG_MAIN)
        head.pack(fill=tk.X, padx=28, pady=(24, 0))
        tk.Label(head, text="Installed modpacks", bg=BG_MAIN, fg=TEXT_MAIN,
                 font=(UI_FONT, 18, "bold")).pack(side=tk.LEFT)
        flat_button(head, "Open folder", self.open_folder).pack(side=tk.RIGHT)
        self.summary = tk.Label(self, bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="w")
        self.summary.pack(fill=tk.X, padx=28, pady=(14, 6))
        self.list = ScrollList(self)
        self.list.pack(fill=tk.BOTH, expand=True, padx=(28, 16), pady=(0, 16))
        self.render()

    def open_folder(self):
        path = os.path.join(self.app.mc_dir, "instances")
        os.makedirs(path, exist_ok=True)
        self.app.open_path(path)

    def render(self):
        db = load_modpack_db()
        self.list.clear()
        self.summary.config(text=f"{len(db)} modpacks" if db else
                            "No modpack installed yet. Add one from the Modpacks tab.")
        for rec in db:
            f = tk.Frame(self.list.inner, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
            f.pack(fill=tk.X, pady=4, padx=(0, 8))
            f.columnconfigure(0, weight=1)
            tk.Label(f, text=rec.get("name", "?"), bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 11, "bold"),
                     anchor="w").grid(row=0, column=0, sticky="sw", padx=16, pady=(10, 0))
            tk.Label(f, text=f"{rec.get('loader', '').capitalize()} {rec.get('mc', '')}   ·   "
                             f"{len(rec.get('files', []))} files   ·   added {rec.get('time', '')}",
                     bg=BG_PANEL, fg="#5d6470", font=(UI_FONT, 9), anchor="w"
                     ).grid(row=1, column=0, sticky="nw", padx=16, pady=(2, 10))
            flat_button(f, "Uninstall", lambda r=rec: self.remove(r)).grid(row=0, column=1, rowspan=2, padx=14)

    def remove(self, rec):
        if not messagebox.askyesno(
                "Uninstall", f"Delete {rec.get('name')}?\n\nThis removes the {len(rec.get('files', []))} files "
                             "(mods and settings) the pack added. Your worlds and other mods are not touched.",
                parent=self):
            return
        try:
            uninstall_modpack(rec)
        except OSError as exc:
            messagebox.showerror("Error", f"Could not delete some files:\n{exc}\n\nIs the game still running?")
        self.render()


class _Dialog(tk.Toplevel):
    def __init__(self, page, title, height=270):
        super().__init__(page)
        self.page = page
        self.title(title)
        self.configure(bg=BG_PANEL)
        self.resizable(False, False)
        self.transient(page.winfo_toplevel())
        w = 500
        x = page.winfo_rootx() + max(0, (page.winfo_width() - w) // 2)
        y = page.winfo_rooty() + 120
        self.geometry(f"{w}x{height}+{x}+{y}")
        self.after(100, self._grab)

    def _grab(self):
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def label(self, text, fg=TEXT_MAIN, font=None, pady=(0, 0)):
        lbl = tk.Label(self, text=text, bg=BG_PANEL, fg=fg, font=font or (UI_FONT, 10),
                       anchor="w", justify="left", wraplength=450)
        lbl.pack(fill=tk.X, padx=26, pady=pady)
        return lbl

    def combo(self, var):
        box = ttk.Combobox(self, textvariable=var, state="readonly", style="Void.TCombobox", font=(UI_FONT, 11))
        box.pack(fill=tk.X, padx=26, pady=(4, 0))
        return box

    def buttons(self, ok_text, ok_cmd):
        line = tk.Frame(self, bg=BG_PANEL)
        line.pack(side=tk.BOTTOM, fill=tk.X, padx=26, pady=20)
        self.ok_btn = flat_button(line, ok_text, ok_cmd, primary=True)
        self.ok_btn.pack(side=tk.RIGHT)
        flat_button(line, "Cancel", self.destroy).pack(side=tk.RIGHT, padx=8)


class AddDialog(_Dialog):
    def __init__(self, page, item, loader, mc):
        super().__init__(page, f"Add {item['title']}", 370 if page.kind == "datapack" else 300)
        self.item, self.loader, self.mc, self.kind = item, loader, mc, page.kind
        self.versions = []
        self.gen = 0
        self.label(item["title"], font=(UI_FONT, 14, "bold"), pady=(22, 0))
        if self.kind != "mod":
            target = f"For Minecraft {mc}" if mc else "For any Minecraft version"
        else:
            target = f"For {loader.capitalize()} {mc}"
        self.label(target, fg=TEXT_DIM, pady=(2, 16))
        if self.kind == "datapack":
            self.worlds = world_folders(page.app.saves_dir())
            self.label("World")
            self.wcb = self.combo(tk.StringVar())
            self.wcb.config(values=[n if n == f else f"{n}   ({f})" for n, f in self.worlds])
            self.wcb.current(0)
        self.label("Version", pady=(10, 0) if self.kind == "datapack" else (0, 0))
        self.ver_var = tk.StringVar(value="Loading…")
        self.cb = self.combo(self.ver_var)
        self.all_var = tk.BooleanVar(value=False)
        if mc:
            tk.Checkbutton(self, text="Show all Minecraft versions", variable=self.all_var, command=self.load,
                           bg=BG_PANEL, fg=TEXT_DIM, selectcolor=BG_INPUT, activebackground=BG_PANEL,
                           activeforeground=TEXT_MAIN, highlightthickness=0, bd=0,
                           font=(UI_FONT, 9)).pack(anchor="w", padx=22, pady=(8, 0))
        self.msg = self.label("", fg=TEXT_DIM, pady=(4, 0))
        self.buttons("Add", self.confirm)
        self.ok_btn.config(state="disabled")
        self.load()

    def load(self):
        self.gen += 1
        gen = self.gen
        self.ver_var.set("Loading…")
        self.cb.config(values=[])
        self.ok_btn.config(state="disabled")
        threading.Thread(target=self._fetch, args=(gen,), daemon=True).start()

    def _fetch(self, gen):
        mc = None if self.all_var.get() else self.mc
        kind = self.kind
        try:
            if self.item["source"] == "modrinth":
                vs = mr_versions(self.item["id"], mc, self.loader, kind)
            elif self.item["source"] == "github":
                vs = gh_versions(self.item["id"], mc, self.loader, kind)
            else:
                vs = cf_files(self.page.app.cf_key(), self.item["id"], mc, self.loader, kind)
            self.page.after(0, lambda: self._fill(gen, vs))
        except Exception as exc:
            self.page.after(0, lambda e=exc: self._fail(gen, e))

    def _fail(self, gen, exc):
        if gen == self.gen and self.winfo_exists():
            self.ver_var.set("Error")
            self.msg.config(text=str(exc), fg=ERR)

    def _fill(self, gen, vs):
        if gen != self.gen or not self.winfo_exists():
            return
        self.versions = vs
        if not vs:
            self.ver_var.set("No compatible version")
            what = f"{self.loader.capitalize()} {self.mc}" if self.kind == "mod" else f"Minecraft {self.mc}"
            self.msg.config(text=f"Nothing for {what}. Try \"Show all Minecraft versions\".", fg=TEXT_DIM)
            return
        if self.kind == "datapack":
            note = "The pack applies to that world only. Type /reload in the game or reopen the world."
        elif self.kind == "shader":
            note = "Shaders need Iris (Fabric) or OptiFine. Enable it in Video Settings > Shader Packs."
        elif self.kind == "modpack":
            note = "Mods and settings go into the matching Forge/Fabric folder. Pick that version on Home to play."
        elif self.kind == "world":
            note = "The world is unzipped into your saves folder. Find it in Singleplayer."
        elif self.kind == "pack":
            note = "Enable the pack in the game: Options > Resource Packs."
        elif self.item["source"] == "github":
            note = "Check the mod's GitHub page for the mods it needs."
        else:
            note = "Required mods (like Fabric API) are added automatically."
        self.msg.config(text=note, fg=TEXT_DIM)
        self.cb.config(values=[v["label"] for v in vs])
        self.cb.current(0)
        self.ok_btn.config(state="normal")

    def confirm(self):
        idx = self.cb.current()
        if idx < 0 or idx >= len(self.versions):
            return
        if self.kind == "datapack":
            wi = self.wcb.current()
            if wi < 0:
                return
            self.page.datapack_world = self.worlds[wi][1]
        self.page.install(self.item, self.versions[idx], self.loader, self.mc)
        self.destroy()


class WorldPickDialog(_Dialog):
    def __init__(self, page, worlds, on_ok):
        super().__init__(page, "Choose a world", 230)
        self.worlds, self.on_ok = worlds, on_ok
        self.label("Add the data pack to which world?", font=(UI_FONT, 12, "bold"), pady=(22, 8))
        self.cb = self.combo(tk.StringVar())
        self.cb.config(values=[n if n == f else f"{n}   ({f})" for n, f in worlds])
        self.cb.current(0)
        self.buttons("Add", self.confirm)

    def confirm(self):
        i = self.cb.current()
        if i >= 0:
            self.on_ok(self.worlds[i][1])
        self.destroy()


class OptiFineDialog(_Dialog):
    def __init__(self, page, loader, mc):
        super().__init__(page, "Add OptiFine", 300)
        self.loader, self.mc = loader, mc
        self.map = {}
        self.label("OptiFine", font=(UI_FONT, 14, "bold"), pady=(22, 0))
        if loader == "forge":
            how = "Added to your Forge mods folder."
        else:
            how = "Installed as its own version (Loader: OptiFine on Home)."
        self.label(how, fg=TEXT_DIM, pady=(2, 16))
        self.label("Version")
        self.ver_var = tk.StringVar(value="Loading…")
        self.cb = self.combo(self.ver_var)
        self.msg = self.label("", fg=TEXT_DIM, pady=(10, 0))
        self.buttons("Add", self.confirm)
        self.ok_btn.config(state="disabled")
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        try:
            m = self.page.app.opti_map or fetch_optifine_map()
            self.page.app.opti_map = m
            self.page.after(0, lambda: self._fill(m))
        except Exception as exc:
            self.page.after(0, lambda e=exc: self._fail(e))

    def _fail(self, exc):
        if self.winfo_exists():
            self.ver_var.set("Error")
            self.msg.config(text=str(exc), fg=ERR)

    def _fill(self, m):
        if not self.winfo_exists():
            return
        keys = [k for k in m if not self.mc or k.startswith(self.mc + " (")]
        self.map = {k: m[k] for k in keys}
        if not keys:
            self.ver_var.set("No OptiFine for this version")
            self.msg.config(text="OptiFine does not exist for this Minecraft version.", fg=TEXT_DIM)
            return
        self.cb.config(values=keys)
        self.cb.current(0)
        self.ok_btn.config(state="normal")

    def confirm(self):
        key = self.cb.get()
        if key not in self.map:
            return
        filename = self.map[key]
        self.page.install_optifine(self.loader, self.mc, filename)
        self.destroy()


# ==================== APPLICATION ====================
class VoidLauncher:
    def __init__(self, root):
        self.root = root
        root.title("VoidLauncher")
        root.geometry("1000x640")
        root.minsize(920, 580)
        root.configure(bg=BG_MAIN)

        self.mc_dir = minecraft_launcher_lib.utils.get_minecraft_directory()
        self.cfg = self.load_config()
        self.max_ram = get_total_ram_gb()
        self.ram_var = tk.IntVar(value=max(1, min(self.cfg.get("ram", 4), self.max_ram)))
        self.close_var = tk.BooleanVar(value=self.cfg.get("close_on_launch", False))
        self.user_var = tk.StringVar(value=self.cfg.get("username", "Player"))
        self.type_var = tk.StringVar(value=self.cfg.get("loader", "Vanilla"))
        self.ver_var = tk.StringVar()
        self.busy = False
        self.cf_var = tk.StringVar(value=self.cfg.get("curseforge_key", ""))
        self.opti_map = {}   # "1.20.1 (HD_U_I6)" -> OptiFine_1.20.1_HD_U_I6.jar

        self.logo = tk.PhotoImage(data=LOGO_B64)
        try:
            root.iconphoto(True, self.logo)
        except Exception:
            pass

        self.setup_styles()
        self.build_layout()
        self.show_page("home")
        self.load_versions()
        self.check_online()
        root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- config ----------
    def load_config(self):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_config(self):
        data = {
            "username": self.user_var.get(),
            "loader": self.type_var.get(),
            "ram": self.ram_var.get(),
            "close_on_launch": self.close_var.get(),
            "curseforge_key": self.cf_key(),
        }
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f)
        except Exception:
            pass

    def on_close(self):
        self.save_config()
        self.root.destroy()

    # ---------- styles ----------
    def setup_styles(self):
        st = ttk.Style()
        st.theme_use("clam")
        st.configure("Void.TCombobox",
                     fieldbackground=BG_INPUT, background=BG_INPUT, foreground=TEXT_MAIN,
                     arrowcolor=TEXT_MAIN, bordercolor=BORDER, lightcolor=BORDER,
                     darkcolor=BORDER, selectbackground=BG_INPUT, selectforeground=TEXT_MAIN,
                     padding=8, relief="flat")
        st.map("Void.TCombobox",
               fieldbackground=[("readonly", BG_INPUT)],
               foreground=[("readonly", TEXT_MAIN)],
               selectbackground=[("readonly", BG_INPUT)],
               selectforeground=[("readonly", TEXT_MAIN)],
               bordercolor=[("focus", BLUE)],
               lightcolor=[("focus", BLUE)],
               darkcolor=[("focus", BLUE)],
               arrowcolor=[("active", BLUE_HOT)])
        st.configure("Void.Vertical.TScrollbar", background=BORDER, troughcolor=BG_MAIN, bordercolor=BG_MAIN,
                     lightcolor=BORDER, darkcolor=BORDER, arrowcolor=BG_MAIN, relief="flat")
        st.map("Void.Vertical.TScrollbar", background=[("active", "#3a3f4b")])
        self.root.option_add("*TCombobox*Listbox.background", BG_INPUT)
        self.root.option_add("*TCombobox*Listbox.foreground", TEXT_MAIN)
        self.root.option_add("*TCombobox*Listbox.selectBackground", BLUE)
        self.root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")
        self.root.option_add("*TCombobox*Listbox.font", (UI_FONT, 11))
        self.root.option_add("*TCombobox*Listbox.borderWidth", 0)

    # ---------- layout ----------
    def build_layout(self):
        self.side = tk.Frame(self.root, bg=BG_SIDE, width=230)
        self.side.pack(side=tk.LEFT, fill=tk.Y)
        self.side.pack_propagate(False)
        tk.Frame(self.root, bg=BORDER, width=1).pack(side=tk.LEFT, fill=tk.Y)

        tk.Frame(self.side, bg=BG_SIDE, height=24).pack()
        self.nav = {
            "home": NavItem(self.side, "⌂", "Home", lambda: self.show_page("home")),
            "voidserver": NavItem(self.side, "◈", "VoidServer", lambda: self.show_page("voidserver")),
            "mods": NavItem(self.side, "▦", "Mods", lambda: self.show_page("mods")),
            "modpacks": NavItem(self.side, "❖", "Modpacks", lambda: self.show_page("modpacks")),
            "datapacks": NavItem(self.side, "▤", "Data Packs", lambda: self.show_page("datapacks")),
            "packs": NavItem(self.side, "▣", "Resource Packs", lambda: self.show_page("packs")),
            "shaders": NavItem(self.side, "✦", "Shaders", lambda: self.show_page("shaders")),
            "worlds": NavItem(self.side, "◉", "Worlds", lambda: self.show_page("worlds")),
            "settings": NavItem(self.side, "⚙", "Settings", lambda: self.show_page("settings")),
            "about": NavItem(self.side, "ⓘ", "About", lambda: self.show_page("about")),
        }
        for n in self.nav.values():
            n.pack(fill=tk.X)

        online = tk.Frame(self.side, bg=BG_SIDE)
        online.pack(side=tk.BOTTOM, fill=tk.X, padx=22, pady=22)
        self.dot = tk.Canvas(online, width=14, height=14, bg=BG_SIDE, highlightthickness=0)
        self.dot.pack(side=tk.LEFT)
        self.dot_item = self.dot.create_oval(2, 2, 12, 12, fill=TEXT_DIM, outline="")
        self.online_lbl = tk.Label(online, text="Checking…", bg=BG_SIDE, fg=TEXT_DIM, font=(UI_FONT, 10))
        self.online_lbl.pack(side=tk.LEFT, padx=8)

        self.content = tk.Frame(self.root, bg=BG_MAIN)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.pages = {
            "home": self.build_home(),
            "voidserver": self.build_voidserver(),
            "mods": ContentPage(self.content, self, "mod"),
            "modpacks": ContentPage(self.content, self, "modpack"),
            "datapacks": ContentPage(self.content, self, "datapack"),
            "packs": ContentPage(self.content, self, "pack"),
            "shaders": ContentPage(self.content, self, "shader"),
            "worlds": ContentPage(self.content, self, "world"),
            "settings": self.build_settings(),
            "about": self.build_about(),
        }

    def show_page(self, name):
        for k, p in self.pages.items():
            p.pack_forget()
            self.nav[k].set_active(False)
        self.pages[name].pack(fill=tk.BOTH, expand=True)
        self.nav[name].set_active(True)
        if name in ("mods", "modpacks", "datapacks", "packs", "shaders", "worlds"):
            self.pages[name].refresh()
        if name == "about":
            self.refresh_about()

    # ---------- Home page ----------
    def build_home(self):
        cv = tk.Canvas(self.content, bg=BG_MAIN, highlightthickness=0)
        self.home = cv

        card = tk.Frame(cv, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        card.columnconfigure(1, weight=1)

        def row(r, label, kind):
            icon = tk.Canvas(card, width=60, height=52, bg=BG_PANEL, highlightthickness=0)
            icon.grid(row=r, column=0, padx=(22, 14), pady=(18 if r == 0 else 8, 8), sticky="n")
            if kind == "user":
                draw_user(icon, 10, 2)
            elif kind == "cube":
                icon.create_image(30, 26, image=self.logo)
            else:
                icon.create_text(30, 26, text="⚙", fill=TEXT_DIM, font=("Segoe UI Symbol", 26))
            box = tk.Frame(card, bg=BG_PANEL)
            box.grid(row=r, column=1, sticky="ew", padx=(0, 24), pady=(14 if r == 0 else 4, 6))
            tk.Label(box, text=label, bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 11)).pack(anchor="w")
            return box

        b = row(0, "Username", "user")
        self.entry = tk.Entry(b, textvariable=self.user_var, bg=BG_INPUT, fg=TEXT_MAIN,
                              insertbackground=BLUE, relief="flat", font=(UI_FONT, 12),
                              highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLUE)
        self.entry.pack(fill=tk.X, ipady=8, pady=(4, 0))

        b = row(1, "Loader", "cube")
        self.type_box = ttk.Combobox(b, textvariable=self.type_var, values=["Vanilla", "Forge", "Fabric", "OptiFine"],
                                     state="readonly", style="Void.TCombobox", font=(UI_FONT, 12))
        self.type_box.pack(fill=tk.X, pady=(4, 0))
        self.type_box.bind("<<ComboboxSelected>>", lambda e: self.load_versions())

        b = row(2, "Version", "gear")
        self.ver_box = ttk.Combobox(b, textvariable=self.ver_var, state="readonly",
                                    style="Void.TCombobox", font=(UI_FONT, 12))
        self.ver_box.pack(fill=tk.X, pady=(4, 0))
        tk.Frame(card, bg=BG_PANEL, height=14).grid(row=3, column=0)

        self.play = PixelButton(cv, self.run_launch)

        self.status = tk.Label(cv, text="Ready", bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10))
        self.progress = tk.Canvas(cv, width=340, height=4, bg=BORDER, highlightthickness=0)
        self.bar = self.progress.create_rectangle(0, 0, 0, 4, fill=BLUE, outline="")

        self.w_card = cv.create_window(0, 0, window=card, anchor="n", width=480)
        self.w_play = cv.create_window(0, 0, window=self.play, anchor="n")
        self.w_prog = cv.create_window(0, 0, window=self.progress, anchor="n")
        self.w_status = cv.create_window(0, 0, window=self.status, anchor="n")
        self._card = card
        cv.bind("<Configure>", self.layout_home)
        return cv

    def layout_home(self, event=None):
        cv = self.home
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 50:
            return
        cv.delete("bg")
        cv.delete("title")
        # background blocks, denser towards the edges
        cs = 48
        for gx in range(w // cs + 1):
            for gy in range(h // cs + 1):
                rnd = random.Random(gx * 7919 + gy * 104729)
                d = abs((gx * cs + cs / 2) - w / 2) / (w / 2)
                if rnd.random() < (d ** 2) * 0.38:
                    shade = rnd.choice(["#0f1114", "#111317", "#0d0e11", "#14161a"])
                    cv.create_rectangle(gx * cs, gy * cs, gx * cs + cs, gy * cs + cs,
                                        fill=shade, outline="", tags="bg")
        cv.tag_lower("bg")

        scale = max(4, min(8, (w - 80) // 72))
        title_y = max(30, int(h * 0.07))
        draw_runs_centered(cv, w // 2, title_y,
                           [("Void", BLUE, BLUE_DARK), ("Launcher", "#e6e8ec", "#5a5f69")],
                           scale, "title")
        y = title_y + 7 * scale + 54
        card_h = self._card.winfo_reqheight()
        cv.coords(self.w_card, w // 2, y)
        y += card_h + 30
        cv.coords(self.w_play, w // 2, y)
        y += 62 + 16
        cv.coords(self.w_prog, w // 2, y)
        cv.coords(self.w_status, w // 2, y + 12)

    # ---------- VoidServer page ----------
    def build_voidserver(self):
<<<<<<< HEAD
        cv = tk.Canvas(self.content, bg=BG_MAIN, highlightthickness=0)
        self.vs_canvas = cv
        self.vs_logo = self.logo.zoom(2)

        card = tk.Frame(cv, bg=BG_PANEL, highlightbackground=BLUE_DARK, highlightthickness=1)
        tk.Label(card, text="Username", bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 11)
                 ).pack(anchor="w", padx=24, pady=(20, 4))
        e = tk.Entry(card, textvariable=self.user_var, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=BLUE,
                     relief="flat", font=(UI_FONT, 12), highlightthickness=1,
                     highlightbackground=BORDER, highlightcolor=BLUE)
        e.pack(fill=tk.X, padx=24, ipady=8, pady=(0, 22))
        e.bind("<FocusOut>", lambda ev: self.save_config())

        self.vs_btn = PixelButton(cv, self.run_voidserver, label="Join")
        self.vs_progress = tk.Canvas(cv, width=340, height=4, bg=BORDER, highlightthickness=0)
        self.vs_bar = self.vs_progress.create_rectangle(0, 0, 0, 4, fill=BLUE, outline="")
        self.vs_status = tk.Label(cv, text="Ready", bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10))

        self.vs_w_card = cv.create_window(0, 0, window=card, anchor="n", width=480)
        self.vs_w_btn = cv.create_window(0, 0, window=self.vs_btn, anchor="n")
        self.vs_w_prog = cv.create_window(0, 0, window=self.vs_progress, anchor="n")
        self.vs_w_status = cv.create_window(0, 0, window=self.vs_status, anchor="n")
        self.vs_card = card
        cv.bind("<Configure>", self.layout_voidserver)
        return cv

    def layout_voidserver(self, event=None):
        cv = self.vs_canvas
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 50:
            return
        for tag in ("bg", "title", "logo"):
            cv.delete(tag)
        # background blocks, denser towards the edges
        cs = 48
        for gx in range(w // cs + 1):
            for gy in range(h // cs + 1):
                rnd = random.Random(gx * 7919 + gy * 104729)
                d = abs((gx * cs + cs / 2) - w / 2) / (w / 2)
                if rnd.random() < (d ** 2) * 0.38:
                    shade = rnd.choice(["#0f1114", "#111317", "#0d0e11", "#14161a"])
                    cv.create_rectangle(gx * cs, gy * cs, gx * cs + cs, gy * cs + cs,
                                        fill=shade, outline="", tags="bg")
        # soft blue glow behind the logo
        y = max(18, int(h * 0.04))
        show_logo = h >= 560
        if show_logo:
            lw, lh = self.vs_logo.width(), self.vs_logo.height()
            for i, (pad, col) in enumerate(((46, "#0d1524"), (30, "#0f1b33"), (16, "#12244a"))):
                cv.create_rectangle(w // 2 - lw // 2 - pad, y + lh // 2 - pad // 2 - 16,
                                    w // 2 + lw // 2 + pad, y + lh // 2 + pad // 2 + 16,
                                    fill=col, outline="", tags="logo")
            cv.create_image(w // 2, y + lh // 2, image=self.vs_logo, tags="logo")
            y += lh + 26
        scale = max(4, min(7, (w - 80) // 90))
        draw_runs_centered(cv, w // 2, y,
                           [("Void", BLUE, BLUE_DARK), ("Server", "#e6e8ec", "#5a5f69")],
                           scale, "title")
        y += 7 * scale + 22
        cv.create_text(w // 2, y, text="Everything installs itself. One click and you are in.",
                       fill=TEXT_DIM, font=(UI_FONT, 11), tags="title")
        y += 34
        cv.coords(self.vs_w_card, w // 2, y)
        y += self.vs_card.winfo_reqheight() + 28
        cv.coords(self.vs_w_btn, w // 2, y)
        y += 62 + 16
        cv.coords(self.vs_w_prog, w // 2, y)
        cv.coords(self.vs_w_status, w // 2, y + 12)
=======
        f = tk.Frame(self.content, bg=BG_MAIN)
        inner = tk.Frame(f, bg=BG_MAIN)
        inner.pack(anchor="nw", padx=56, pady=36, fill=tk.X)
        tk.Label(inner, text="VoidServer", bg=BG_MAIN, fg=TEXT_MAIN, font=(UI_FONT, 22, "bold")).pack(anchor="w")
        tk.Label(inner, text="One click: Minecraft, Java, Forge and the mods (from GitHub) download by themselves, then the game joins the server.",
                 bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10)).pack(anchor="w", pady=(4, 0))

        card = tk.Frame(inner, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        card.pack(anchor="w", pady=(22, 0), fill=tk.X)
        mods_txt = ", ".join(re.split(r"[-_]\d", m[0][:-4])[0] for m in VOIDSERVER_MODS if m[1])
        for label, value in (("Server", VOIDSERVER_HOST if VOIDSERVER_PORT == "25565" else f"{VOIDSERVER_HOST}:{VOIDSERVER_PORT}"),
                             ("Minecraft", VOIDSERVER_MC), ("Forge", VOIDSERVER_FORGE.split("-", 1)[1]),
                             ("Mods", mods_txt)):
            line = tk.Frame(card, bg=BG_PANEL)
            line.pack(fill=tk.X, padx=18, pady=(10, 0))
            tk.Label(line, text=label, width=10, anchor="w", bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10)).pack(side=tk.LEFT)
            tk.Label(line, text=value, anchor="w", justify="left", wraplength=420, bg=BG_PANEL, fg=TEXT_MAIN,
                     font=(UI_FONT, 10)).pack(side=tk.LEFT, fill=tk.X)
        tk.Frame(card, bg=BG_PANEL, height=12).pack()

        tk.Label(inner, text="Username", bg=BG_MAIN, fg=TEXT_MAIN, font=(UI_FONT, 12)).pack(anchor="w", pady=(18, 4))
        e = tk.Entry(inner, textvariable=self.user_var, bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=BLUE,
                     relief="flat", font=(UI_FONT, 11), width=30, highlightthickness=1,
                     highlightbackground=BORDER, highlightcolor=BLUE)
        e.pack(anchor="w", ipady=6)
        e.bind("<FocusOut>", lambda ev: self.save_config())

        self.vs_btn = flat_button(inner, "JOIN VOIDSERVER", self.run_voidserver, primary=True)
        self.vs_btn.config(font=(UI_FONT, 14, "bold"), padx=48, pady=12)
        self.vs_btn.pack(anchor="w", pady=(24, 0))
        self.vs_progress = tk.Canvas(inner, width=340, height=4, bg=BORDER, highlightthickness=0)
        self.vs_progress.pack(anchor="w", pady=(18, 0))
        self.vs_bar = self.vs_progress.create_rectangle(0, 0, 0, 4, fill=BLUE, outline="")
        self.vs_status = tk.Label(inner, text="Ready", bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10))
        self.vs_status.pack(anchor="w", pady=(6, 0))
        return f
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad

    def vs_set_status(self, text, color=TEXT_DIM):
        self.vs_status.config(text=text, fg=color)

    def vs_set_progress(self, ratio):
        self.vs_progress.coords(self.vs_bar, 0, 0, int(340 * max(0.0, min(1.0, ratio))), 4)

    def vs_dir(self):
        return self.instance_dir("voidserver", VOIDSERVER_MC)

    def run_voidserver(self):
        if self.busy:
            return
        if VOIDSERVER_HOST.startswith("CHANGE-ME"):
            messagebox.showerror("VoidServer", "Set VOIDSERVER_HOST (your playit address) at the top of launcher.py.")
            return
        name = re.sub(r"[^A-Za-z0-9_]", "", self.user_var.get())[:16] or "Player"
        self.user_var.set(name)
        self.save_config()
        self.busy = True
        self.play.set_disabled(True)
<<<<<<< HEAD
        self.vs_btn.set_disabled(True)
=======
        self.vs_btn.config(state="disabled")
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
        ram = max(1, min(self.ram_var.get(), self.max_ram))
        threading.Thread(target=self._launch_voidserver, args=(name, ram), daemon=True).start()

    def _launch_voidserver(self, name, ram):
        ui = self.root.after
        state = {"max": 1}
        callback = {
            "setStatus": lambda s: ui(0, lambda: self.vs_set_status(s, BLUE)),
            "setMax": lambda m: state.update(max=max(1, m)),
            "setProgress": lambda p: ui(0, lambda: self.vs_set_progress(p / state["max"])),
        }
        try:
<<<<<<< HEAD
            ui(0, lambda: self.vs_set_status("Downloading Minecraft and Java…", BLUE))
=======
            ui(0, lambda: self.vs_set_status(f"Downloading Minecraft {VOIDSERVER_MC} and Java…", BLUE))
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
            minecraft_launcher_lib.install.install_minecraft_version(VOIDSERVER_MC, self.mc_dir, callback=callback)
            profiles = os.path.join(self.mc_dir, "launcher_profiles.json")
            if not os.path.exists(profiles):
                with open(profiles, "w", encoding="utf-8") as f:
                    json.dump({"profiles": {}, "version": 3}, f)
<<<<<<< HEAD
            ui(0, lambda: self.vs_set_status("Installing Forge…", BLUE))
=======
            ui(0, lambda: self.vs_set_status(f"Installing Forge {VOIDSERVER_FORGE}…", BLUE))
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
            extra = {}
            if "java" in inspect.signature(minecraft_launcher_lib.forge.install_forge_version).parameters:
                extra["java"] = self._find_java(VOIDSERVER_MC)     # Java 17 downloaded with Minecraft
            minecraft_launcher_lib.forge.install_forge_version(VOIDSERVER_FORGE, self.mc_dir,
                                                               callback=callback, **extra)
            version_id = minecraft_launcher_lib.forge.forge_to_installed_version(VOIDSERVER_FORGE)

            game_dir = self.vs_dir()
            ensure_voidserver_mods(
                os.path.join(game_dir, "mods"), VOIDSERVER_LOCAL_MODS,
                on_status=lambda s: ui(0, lambda: self.vs_set_status(s, BLUE)),
                on_progress=lambda r: ui(0, lambda: self.vs_set_progress(r)))

            menu_ok = os.path.isfile(os.path.join(game_dir, "mods", "voidmenu.jar"))
            ui(0, lambda: (self.vs_set_progress(1), self.vs_set_status(
                "Starting the game…" if menu_ok else "Menu mod unavailable: joining the server directly…", BLUE)))
            options = {
                "username": name,
                "uuid": str(uuid.uuid3(uuid.NAMESPACE_DNS, "OfflinePlayer:" + name)),
                "token": "0",
                "jvmArguments": [f"-Xmx{ram}G", "-Xms512M",
                                 f"-Dvoidmenu.server={VOIDSERVER_HOST}:{VOIDSERVER_PORT}"],
                "gameDirectory": game_dir,
            }
            if not menu_ok:      # without the menu mod, skip the menu and join straight away
                options["server"] = VOIDSERVER_HOST
                options["port"] = VOIDSERVER_PORT
            cmd = minecraft_launcher_lib.command.get_minecraft_command(version_id, self.mc_dir, options)
            flags = 0x08000000 if sys.platform.startswith("win") else 0
            subprocess.Popen(cmd, cwd=game_dir, creationflags=flags)
            ui(0, lambda: self.vs_set_status("Have fun!", OK))
            if self.close_var.get():
                ui(1500, self.on_close)
        except Exception as exc:
            ui(0, lambda e=exc: messagebox.showerror("VoidServer", f"Launch failed:\n{e}"))
            ui(0, lambda: self.vs_set_status("Launch error", ERR))
        finally:
            def done():
                self.busy = False
                self.play.set_disabled(False)
<<<<<<< HEAD
                self.vs_btn.set_disabled(False)
=======
                self.vs_btn.config(state="normal")
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
                self.vs_set_progress(0)
            ui(0, done)

    # ---------- Settings page ----------
    def build_settings(self):
        f = tk.Frame(self.content, bg=BG_MAIN)
        inner = tk.Frame(f, bg=BG_MAIN)
        inner.pack(anchor="nw", padx=56, pady=44, fill=tk.X)
        tk.Label(inner, text="Settings", bg=BG_MAIN, fg=TEXT_MAIN, font=(UI_FONT, 22, "bold")).pack(anchor="w")

        tk.Label(inner, text="Memory allocated to the game", bg=BG_MAIN, fg=TEXT_MAIN,
                 font=(UI_FONT, 12)).pack(anchor="w", pady=(32, 6))
        line = tk.Frame(inner, bg=BG_MAIN)
        line.pack(fill=tk.X)
        self.ram_scale = tk.Scale(line, from_=1, to=self.max_ram, orient=tk.HORIZONTAL, variable=self.ram_var,
                                  showvalue=False, bg=BG_MAIN, fg=TEXT_MAIN, troughcolor=BG_INPUT,
                                  activebackground=BLUE, highlightthickness=0, bd=0, sliderrelief="flat",
                                  length=360, command=self.on_ram_change)
        self.ram_scale.pack(side=tk.LEFT)
        self.ram_lbl = tk.Label(line, bg=BG_MAIN, fg=BLUE, font=(UI_FONT, 12, "bold"))
        self.ram_lbl.pack(side=tk.LEFT, padx=16)
        tk.Label(inner, text=f"Maximum: {self.max_ram} GB (your PC's total memory)", bg=BG_MAIN, fg=TEXT_DIM,
                 font=(UI_FONT, 10)).pack(anchor="w", pady=(4, 0))
        self.on_ram_change(self.ram_var.get())

        tk.Checkbutton(inner, text="Close the launcher when the game starts", variable=self.close_var,
                       bg=BG_MAIN, fg=TEXT_MAIN, selectcolor=BG_INPUT, activebackground=BG_MAIN,
                       activeforeground=TEXT_MAIN, highlightthickness=0, bd=0,
                       font=(UI_FONT, 11)).pack(anchor="w", pady=(28, 0))

        tk.Label(inner, text="CurseForge API key (optional, for the Mods and Resource Packs tabs)", bg=BG_MAIN, fg=TEXT_MAIN,
                 font=(UI_FONT, 12)).pack(anchor="w", pady=(32, 6))
        key_entry = tk.Entry(inner, textvariable=self.cf_var, show="•", bg=BG_INPUT, fg=TEXT_MAIN,
                             insertbackground=BLUE, relief="flat", font=(UI_FONT, 11), width=46,
                             highlightthickness=1, highlightbackground=BORDER, highlightcolor=BLUE)
        key_entry.pack(anchor="w", ipady=6)
        key_entry.bind("<FocusOut>", lambda e: self.save_config())

        tk.Label(inner, text="Game folder", bg=BG_MAIN, fg=TEXT_MAIN,
                 font=(UI_FONT, 12)).pack(anchor="w", pady=(32, 6))
        tk.Label(inner, text=self.mc_dir, bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 10)).pack(anchor="w")
        open_btn = tk.Button(inner, text="Open folder", command=self.open_dir, bg=BG_INPUT,
                             fg=TEXT_MAIN, relief="flat", bd=0, padx=16, pady=8, cursor="hand2",
                             activebackground=BORDER, activeforeground=TEXT_MAIN, font=(UI_FONT, 10))
        open_btn.pack(anchor="w", pady=(12, 0))
        return f

    def on_ram_change(self, value):
        ram = max(1, min(int(float(value)), self.max_ram))
        if ram != self.ram_var.get():
            self.ram_var.set(ram)
        self.ram_lbl.config(text=f"{ram}/{self.max_ram} GB")

    def open_dir(self):
        try:
            os.makedirs(self.mc_dir, exist_ok=True)
            if sys.platform.startswith("win"):
                os.startfile(self.mc_dir)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", self.mc_dir])
            else:
                subprocess.Popen(["xdg-open", self.mc_dir])
        except Exception as exc:
            messagebox.showerror("Error", f"Could not open the folder: {exc}")

    # ---------- About page ----------
    def build_about(self):
        f = tk.Frame(self.content, bg=BG_MAIN)
        sl = ScrollList(f)
        sl.pack(fill=tk.BOTH, expand=True, padx=(40, 16), pady=(32, 16))
        box = sl.inner
        tk.Label(box, text="About", bg=BG_MAIN, fg=TEXT_MAIN, font=(UI_FONT, 22, "bold")).pack(anchor="w")
        tk.Label(box, text=f"VoidLauncher {APP_VERSION}", bg=BG_MAIN, fg=BLUE,
                 font=(UI_FONT, 13, "bold")).pack(anchor="w", pady=(16, 2))
        tk.Label(box, justify="left", bg=BG_MAIN, fg=TEXT_DIM, font=(UI_FONT, 11),
                 text="A minimalist Minecraft launcher for Windows, macOS and Linux.\n"
                      "Offline mode, no account needed.").pack(anchor="w")

        def card(title):
            c = tk.Frame(box, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
            c.pack(fill=tk.X, pady=(18, 0), padx=(0, 8))
            c.columnconfigure(1, weight=1)
            tk.Label(c, text=title, bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 12, "bold")
                     ).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(16, 8))
            return c

        def link(parent, text, url, **grid):
            lbl = tk.Label(parent, text=text, bg=BG_PANEL, fg=BLUE, cursor="hand2", font=(UI_FONT, 10, "underline"))
            lbl.bind("<Button-1>", lambda e: webbrowser.open(url))
            lbl.grid(**grid)

<<<<<<< HEAD
        # project links
        c = card("VoidStudio")
        links = tk.Frame(c, bg=BG_PANEL)
        links.grid(row=1, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 16))
        project_links = [("GitHub", VOID_GITHUB_URL)]
        if VOID_SITE_URL:
            project_links.insert(0, ("Website", VOID_SITE_URL))
        for i, (name, url) in enumerate(project_links):
            link(links, f"{name}  ·  {url.split('://', 1)[-1].rstrip('/')}", url, row=0, column=i, padx=(0, 22))

=======
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
        # what the launcher can do
        c = card("What you can do")
        features = [
            ("Play", "Vanilla, Forge, Fabric and OptiFine. Forge and Fabric get one game folder per Minecraft version."),
            ("Mods", "Search Modrinth, CurseForge and GitHub. Required mods are added for you, and you can turn mods on or off."),
            ("Modpacks", "Install Modrinth (.mrpack) and CurseForge packs for Forge or Fabric, and remove them cleanly."),
            ("Data Packs", "Add data packs to the world of your choice."),
            ("Resource Packs", "Browse, install and remove texture packs."),
            ("Shaders", "Shader packs for Iris (Fabric) or OptiFine."),
            ("Worlds", "Download or import world zips, list them and delete them."),
        ]
        for i, (name, text) in enumerate(features, start=1):
            tk.Label(c, text=name, bg=BG_PANEL, fg=BLUE, font=(UI_FONT, 10, "bold"), anchor="nw", width=14
                     ).grid(row=i, column=0, sticky="nw", padx=(20, 6), pady=3)
            tk.Label(c, text=text, bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="w", justify="left",
                     wraplength=470).grid(row=i, column=1, sticky="w", padx=(0, 20), pady=3)
        tk.Frame(c, bg=BG_PANEL, height=12).grid(row=len(features) + 1, column=0)

        # folders and files
        self.about_vals = {}
        c = card("Folders and data")
        for i, key in enumerate(("Minecraft folder", "Instances", "Launcher settings", "Image cache",
                                 "Modpacks installed"), start=1):
            tk.Label(c, text=key, bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="nw", width=18
                     ).grid(row=i, column=0, sticky="nw", padx=(20, 6), pady=3)
            self.about_vals[key] = tk.Label(c, bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 10), anchor="w",
                                            justify="left", wraplength=450)
            self.about_vals[key].grid(row=i, column=1, sticky="w", padx=(0, 20), pady=3)
        btns = tk.Frame(c, bg=BG_PANEL)
        btns.grid(row=6, column=0, columnspan=2, sticky="w", padx=20, pady=(10, 4))
        flat_button(btns, "Open Minecraft folder", lambda: self.about_open(self.mc_dir)).pack(side=tk.LEFT)
        flat_button(btns, "Open instances", lambda: self.about_open(os.path.join(self.mc_dir, "instances"))
                    ).pack(side=tk.LEFT, padx=8)
        flat_button(btns, "Clear image cache", self.about_clear_cache).pack(side=tk.LEFT)
        self.about_msg = tk.Label(c, bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 9), anchor="w")
        self.about_msg.grid(row=7, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 14))

        # system
        c = card("System")
        for i, key in enumerate(("Python", "minecraft-launcher-lib", "Pillow", "System", "Memory"), start=1):
            tk.Label(c, text=key, bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10), anchor="nw", width=18
                     ).grid(row=i, column=0, sticky="nw", padx=(20, 6), pady=3)
            self.about_vals[key] = tk.Label(c, bg=BG_PANEL, fg=TEXT_MAIN, font=(UI_FONT, 10), anchor="w",
                                            justify="left", wraplength=450)
            self.about_vals[key].grid(row=i, column=1, sticky="w", padx=(0, 20), pady=3)
        line = tk.Frame(c, bg=BG_PANEL)
        line.grid(row=6, column=0, columnspan=2, sticky="w", padx=20, pady=(10, 16))
        flat_button(line, "Copy debug info", self.about_copy).pack(side=tk.LEFT)
        self.about_hint = tk.Label(line, text="Handy to paste when you report a problem.", bg=BG_PANEL,
                                   fg="#5d6470", font=(UI_FONT, 9))
        self.about_hint.pack(side=tk.LEFT, padx=12)

        # credits
        c = card("Credits")
        tk.Label(c, justify="left", bg=BG_PANEL, fg=TEXT_DIM, font=(UI_FONT, 10), wraplength=560, anchor="w",
                 text="Built with Python, Tkinter and minecraft-launcher-lib.\n"
                      "Mods, packs, shaders and worlds come from the sites below."
                 ).grid(row=1, column=0, columnspan=2, sticky="w", padx=20)
        links = tk.Frame(c, bg=BG_PANEL)
        links.grid(row=2, column=0, columnspan=2, sticky="w", padx=20, pady=(8, 0))
        for i, (name, url) in enumerate((("Modrinth", "https://modrinth.com"),
                                         ("CurseForge", "https://www.curseforge.com/minecraft"),
                                         ("GitHub", "https://github.com"),
                                         ("OptiFine", OPTIFINE_URL))):
            link(links, name, url, row=0, column=i, padx=(0, 16))
        tk.Label(c, justify="left", bg=BG_PANEL, fg="#5d6470", font=(UI_FONT, 9), wraplength=560, anchor="w",
                 text="VoidLauncher is not affiliated with Mojang Studios or Microsoft. "
                      "Minecraft is a trademark of Mojang Studios."
                 ).grid(row=3, column=0, columnspan=2, sticky="w", padx=20, pady=(12, 16))
        return f

    def refresh_about(self):
        import platform
        try:
            from importlib.metadata import version
            lib = version("minecraft-launcher-lib")
        except Exception:
            lib = "unknown"
        try:
            import PIL
            pil = PIL.__version__
        except Exception:
            pil = "not installed (no images)"
        n = size = 0
        if os.path.isdir(CACHE_DIR):
            for fn in os.listdir(CACHE_DIR):
                fp = os.path.join(CACHE_DIR, fn)
                try:
                    if os.path.isfile(fp):
                        n += 1
                        size += os.path.getsize(fp)
                except OSError:
                    pass
        vals = {
            "Minecraft folder": self.mc_dir,
            "Instances": os.path.join(self.mc_dir, "instances"),
            "Launcher settings": CONFIG_PATH,
            "Image cache": f"{n} files, {fmt_size(size)}" if n else "empty",
            "Modpacks installed": str(len(load_modpack_db())),
            "Python": platform.python_version(),
            "minecraft-launcher-lib": lib,
            "Pillow": pil,
            "System": platform.platform(),
            "Memory": f"{self.max_ram} GB detected, {self.ram_var.get()} GB given to the game",
        }
        for k, v in vals.items():
            self.about_vals[k].config(text=v)
        self.about_info = vals

    def about_open(self, path):
        os.makedirs(path, exist_ok=True)
        self.open_path(path)

    def about_clear_cache(self):
        if not messagebox.askyesno("Image cache", "Delete the cached mod and pack images?\n\n"
                                   "They are downloaded again when needed."):
            return
        removed = 0
        if os.path.isdir(CACHE_DIR):
            for fn in os.listdir(CACHE_DIR):
                if re.fullmatch(r"[0-9a-f]{40}", fn):        # image cache entries only
                    try:
                        os.remove(os.path.join(CACHE_DIR, fn))
                        removed += 1
                    except OSError:
                        pass
        self.refresh_about()
        self.about_msg.config(text=f"{removed} cached images deleted", fg=OK)

    def about_copy(self):
        self.refresh_about()
        text = f"VoidLauncher {APP_VERSION}\n" + "\n".join(f"{k}: {v}" for k, v in self.about_info.items())
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.about_hint.config(text="Debug info copied to the clipboard", fg=OK)

    # ---------- online status ----------
    def check_online(self):
        def work():
            try:
                requests.head("https://launchermeta.mojang.com", timeout=5)
                ok = True
            except Exception:
                ok = False
            self.root.after(0, lambda: self._set_online(ok))
        threading.Thread(target=work, daemon=True).start()

    def _set_online(self, ok):
        self.dot.itemconfig(self.dot_item, fill=OK if ok else ERR)
        self.online_lbl.config(text="Online" if ok else "Offline", fg=TEXT_MAIN if ok else TEXT_DIM)

    # ---------- versions ----------
    def set_status(self, text, color=TEXT_DIM):
        self.status.config(text=text, fg=color)

    def load_versions(self):
        self.set_status("Fetching versions…", BLUE)
        self.ver_var.set("Loading…")
        loader = self.type_var.get()
        threading.Thread(target=self._load_versions, args=(loader,), daemon=True).start()

    def _load_versions(self, t):
        try:
            final = []
            if t == "Vanilla":
                final = [v["id"] for v in minecraft_launcher_lib.utils.get_version_list() if v["type"] == "release"]
            elif t == "Forge":
                url = "https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json"
                promos = requests.get(url, timeout=10).json().get("promos", {})
                best = {}
                for key in promos:
                    mc = key.replace("-recommended", "").replace("-latest", "")
                    rec, lat = f"{mc}-recommended", f"{mc}-latest"
                    if rec in promos:
                        best[mc] = f"{mc}-{promos[rec]} (Recommended)"
                    elif lat in promos:
                        best[mc] = f"{mc}-{promos[lat]} (Latest)"

                def vkey(v):
                    return [int(p) if p.isdigit() else 0 for p in v.split(".")]
                final = [best[m] for m in sorted(best, key=vkey, reverse=True)]
            elif t == "Fabric":
                final = minecraft_launcher_lib.fabric.get_stable_minecraft_versions()
            elif t == "OptiFine":
                self.opti_map = fetch_optifine_map()
                final = list(self.opti_map)

            def update():
                if self.type_var.get() != t:
                    return
                self.ver_box.config(values=final)
                if final:
                    self.ver_box.current(0)
                    self.set_status(f"{len(final)} versions available")
                else:
                    self.ver_var.set("No versions")
                    self.set_status("No versions found", ERR)
            self.root.after(0, update)
        except Exception as exc:
            self.root.after(0, lambda e=exc: (self.ver_var.set("Error"),
                                              self.set_status(f"Error: {e}", ERR)))

    # ---------- mods ----------
    def cf_key(self):
        return self.cf_var.get().strip().strip("\"'").strip()

    def mod_target(self):
        """(loader, mc_version) chosen on Home. loader is 'forge', 'fabric' or None."""
        loader = {"Forge": "forge", "Fabric": "fabric"}.get(self.type_var.get())
        mc = self.ver_var.get().split(" (")[0].split("-")[0]
        if not re.fullmatch(r"\d+\.\d+(\.\d+)?", mc):
            mc = None
        return loader, mc

    def instance_dir(self, loader, mc):
        """Forge/Fabric get one game folder per version so mods never get mixed up."""
        return os.path.join(self.mc_dir, "instances", f"{loader}-{mc}")

    def mods_dir(self, loader, mc):
        return os.path.join(self.instance_dir(loader, mc), "mods")

    def packs_dir(self):
        """Resource packs folder of the version picked on Home (Forge/Fabric have their own folder)."""
        loader, mc = self.mod_target()
        if loader and mc:
            return os.path.join(self.instance_dir(loader, mc), "resourcepacks")
        return os.path.join(self.mc_dir, "resourcepacks")

    def saves_dir(self):
        """Worlds folder of the version picked on Home (Forge/Fabric have their own folder)."""
        loader, mc = self.mod_target()
        if loader and mc:
            return os.path.join(self.instance_dir(loader, mc), "saves")
        return os.path.join(self.mc_dir, "saves")

    def shaders_dir(self):
        """Shader packs folder of the version picked on Home (Forge/Fabric have their own folder)."""
        loader, mc = self.mod_target()
        if loader and mc:
            return os.path.join(self.instance_dir(loader, mc), "shaderpacks")
        return os.path.join(self.mc_dir, "shaderpacks")

    def open_path(self, path):
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as exc:
            messagebox.showerror("Error", f"Could not open the folder: {exc}")

    # ---------- OptiFine ----------
    def _version_exists(self, vid):
        return os.path.isfile(os.path.join(self.mc_dir, "versions", vid, vid + ".json"))

    def _find_java(self, mc):
        try:
            with open(os.path.join(self.mc_dir, "versions", mc, mc + ".json"), encoding="utf-8") as f:
                component = json.load(f)["javaVersion"]["component"]
            path = minecraft_launcher_lib.runtime.get_executable_path(component, self.mc_dir)
            if path:
                return path
        except Exception:
            pass
        try:
            path = minecraft_launcher_lib.utils.get_java_executable()
            if path:
                return path
        except Exception:
            pass
        return "java"

    def _download_optifine(self, filename, ui):
        s = requests.Session()
        s.headers.update(HTTP_HEADERS)
        page = s.get(f"{OPTIFINE_URL}/adloadx?f={filename}", timeout=20).text
        m = re.search(r"""href=['"](downloadx\?f=[^'"]+)['"]""", page)
        if not m:
            raise RuntimeError("Could not find the OptiFine download link.")
        url = f"{OPTIFINE_URL}/" + m.group(1).replace("&amp;", "&")
        dest_dir = os.path.join(self.mc_dir, "optifine")
        os.makedirs(dest_dir, exist_ok=True)
        dest = os.path.join(dest_dir, filename)
        with s.get(url, stream=True, timeout=30) as r:
            r.raise_for_status()
            total = int(r.headers.get("content-length", 0))
            done = 0
            with open(dest, "wb") as f:
                for chunk in r.iter_content(65536):
                    f.write(chunk)
                    done += len(chunk)
                    if total:
                        ui(0, lambda d=done: self.set_progress(d / total))
        if not zipfile.is_zipfile(dest):
            os.remove(dest)
            raise RuntimeError("OptiFine's site did not return the file. Try again in a moment.")
        return dest

    def _install_optifine(self, mc, filename, callback, ui):
        # 1. OptiFine patches an existing vanilla version
        minecraft_launcher_lib.install.install_minecraft_version(mc, self.mc_dir, callback=callback)
        profiles = os.path.join(self.mc_dir, "launcher_profiles.json")
        if not os.path.exists(profiles):
            with open(profiles, "w", encoding="utf-8") as f:
                json.dump({"profiles": {}, "version": 3}, f)

        vid = optifine_version_id(filename)
        if self._version_exists(vid):
            return vid

        # 2. download from optifine.net
        ui(0, lambda: self.set_status("Downloading OptiFine…", BLUE))
        jar = self._download_optifine(filename, ui)

        # 3. run the installer (no window), with a visible fallback
        try:
            ui(0, lambda: self.set_status("Installing OptiFine…", BLUE))
            java = self._find_java(mc)
            flags = 0x08000000 if sys.platform.startswith("win") else 0
            subprocess.run([java, "-cp", jar, "optifine.Installer"], timeout=300, creationflags=flags)
            if not self._version_exists(vid):
                ui(0, lambda: self.set_status("Click Install in the OptiFine window…", BLUE))
                subprocess.run([java, "-cp", jar, "optifine.InstallerFrame"], timeout=900)
        finally:
            try:
                os.remove(jar)
            except OSError:
                pass
        if not self._version_exists(vid):
            raise RuntimeError("The OptiFine installation did not finish.")
        return vid

    # ---------- launch ----------
    def set_progress(self, ratio):
        self.progress.coords(self.bar, 0, 0, int(340 * max(0.0, min(1.0, ratio))), 4)

    def run_launch(self):
        if self.busy:
            return
        v_display = self.ver_var.get()
        if not v_display or "Loading" in v_display or v_display in ("No versions", "Error"):
            return
        name = re.sub(r"[^A-Za-z0-9_]", "", self.user_var.get())[:16] or "Player"
        self.user_var.set(name)
        self.save_config()
        self.busy = True
        self.play.set_disabled(True)
        ram = max(1, min(self.ram_var.get(), self.max_ram))
        t = self.type_var.get()
        opti_file = self.opti_map.get(v_display) if t == "OptiFine" else None
        if t == "OptiFine" and not opti_file:
            return
        v = v_display.split(" (")[0]
        game_dir = self.instance_dir(t.lower(), v.split("-")[0]) if t in ("Forge", "Fabric") else None
        args = (v, t, name, ram, opti_file, game_dir)
        threading.Thread(target=self._launch, args=args, daemon=True).start()

    def _launch(self, v, t, name, ram, opti_file=None, game_dir=None):
        ui = self.root.after
        state = {"max": 1}
        callback = {
            "setStatus": lambda s: ui(0, lambda: self.set_status(s, BLUE)),
            "setMax": lambda m: state.update(max=max(1, m)),
            "setProgress": lambda p: ui(0, lambda: self.set_progress(p / state["max"])),
        }
        try:
            ui(0, lambda: self.set_status(f"Installing {v} ({t})…", BLUE))
            version_id = v
            if t == "Vanilla":
                minecraft_launcher_lib.install.install_minecraft_version(v, self.mc_dir, callback=callback)
            elif t == "Forge":
                minecraft_launcher_lib.forge.install_forge_version(v, self.mc_dir, callback=callback)
                version_id = minecraft_launcher_lib.forge.forge_to_installed_version(v)
            elif t == "Fabric":
                minecraft_launcher_lib.fabric.install_fabric(v, self.mc_dir, callback=callback)
                loader = minecraft_launcher_lib.fabric.get_latest_loader_version()
                version_id = f"fabric-loader-{loader}-{v}"

            elif t == "OptiFine":
                version_id = self._install_optifine(v, opti_file, callback, ui)

            ui(0, lambda: (self.set_progress(1), self.set_status("Launching game…", BLUE)))
            options = {
                "username": name,
                "uuid": str(uuid.uuid3(uuid.NAMESPACE_DNS, "OfflinePlayer:" + name)),
                "token": "0",
                "jvmArguments": [f"-Xmx{ram}G", "-Xms512M"],
            }
            if game_dir:
                os.makedirs(os.path.join(game_dir, "mods"), exist_ok=True)
                os.makedirs(os.path.join(game_dir, "resourcepacks"), exist_ok=True)
                options["gameDirectory"] = game_dir
            cmd = minecraft_launcher_lib.command.get_minecraft_command(version_id, self.mc_dir, options)
            flags = 0x08000000 if sys.platform.startswith("win") else 0
            subprocess.Popen(cmd, cwd=game_dir or self.mc_dir, creationflags=flags)
            ui(0, lambda: self.set_status("Have fun!", OK))
            if self.close_var.get():
                ui(1500, self.on_close)
        except Exception as exc:
            ui(0, lambda e=exc: messagebox.showerror("Error", f"Launch failed:\n{e}"))
            ui(0, lambda: self.set_status("Launch error", ERR))
        finally:
            def done():
                self.busy = False
                self.play.set_disabled(False)
                self.set_progress(0)
            ui(0, done)


if __name__ == "__main__":
    root = tk.Tk()
    VoidLauncher(root)
<<<<<<< HEAD
    root.mainloop()
=======
    root.mainloop()
>>>>>>> 9e1ff50008389cbcd036830f8f8e213cffacc3ad
