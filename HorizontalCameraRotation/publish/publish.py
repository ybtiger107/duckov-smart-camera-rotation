"""Publish Smart Camera Rotation on the Duckov Workshop.

  python publish.py preview [--open]     check everything and draw all pages as preview/index.html
  python publish.py release --dry-run    the same checks and the list of steps, without connecting to Steam
  python publish.py release              first release, after a typed confirmation:
                                         create the item (PRIVATE), upload mod, thumbnail and pictures,
                                         then the page in every language
  python publish.py upload --only PARTS  later updates: content, tags, thumbnail, description, translations
                                         [--lang schinese,koreana] limits the translations

Uses the Steamworks library of the game and the Steam client that is running. No password is
asked for or stored. A new item is private. You make it public yourself on its Workshop page,
and this tool never changes the visibility afterwards.
The mod is taken from the last commit. item.json remembers the item, so an interrupted release
continues with the same item instead of creating a second one.
"""
import argparse, ctypes, html, json, os, re, shutil, subprocess, sys, time, urllib.request, webbrowser
from pathlib import Path

import steam_page
sys.path.insert(0, str(Path(__file__).resolve().parent / "i18n"))
import build as i18n

HERE = Path(__file__).resolve().parent
MOD = HERE.parent
GAME = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Escape from Duckov")
LIBRARY = GAME / "Duckov_Data" / "Plugins" / "x86_64" / "steam_api64.dll"
APP_ID = 3167020
ITEM_FILE = HERE / "item.json"
THUMBNAIL = HERE / "images" / "0-thumbnail.gif"
PICTURES = tuple(i18n.IMAGES.values())
PARTS = ("content", "tags", "thumbnail", "description", "translations")
LANGUAGES = tuple(i18n.LANGS)
# Tags offered by the Duckov Workshop (read from its page, 2027-01-01).
TAGS = {"Weapon", "Equipment & Gear", "Loot & Economy", "Quality of Life", "Cheats & Exploits", "Visual Enhancements", "Sound",
        "Quest & Progression", "Companion & NPC", "Collectibles", "Gameplay", "Multiplayer & Co-op", "Utility", "Medical & Survival"}
TITLE_MAX, DESCRIPTION_MAX, IMAGE_MAX = 128, 7999, 1024 * 1024
PRIVATE = 2                 # ERemoteStoragePublishedFileVisibility
SAMPLE_URL = "https://images.steamusercontent.com/ugc/15261419989331846424/2CA3A1CD37E328151356D18F4CBF2F396511CB7C/"


class Stop(Exception):
    pass


def read_json(path):
    return json.loads(path.read_text("utf-8")) if path.exists() else {}


def save_item(item):
    ITEM_FILE.write_text(json.dumps(item, indent=2) + "\n", "utf-8")


def load():
    cfg = read_json(HERE / "mod.json")
    cfg["changenote"] = (HERE / "changenote.txt").read_text("utf-8").strip()
    cfg["item"] = read_json(ITEM_FILE)
    return cfg


def image_urls(cfg, sample=False):
    """Where the page finds its pictures: an own server, else Steam's copy of the item's gallery."""
    if cfg["image_base"]:
        return {name: cfg["image_base"] + name for name in PICTURES}
    urls = cfg["item"].get("images", {})
    if set(urls) == set(PICTURES):
        return urls
    if sample:
        return {name: SAMPLE_URL for name in PICTURES}
    raise Stop("The pictures are not online yet, so the page would show broken pictures.")


def git(*args, binary=False):
    out = subprocess.run(["git", "-C", str(MOD), *args], capture_output=True, check=True).stdout
    return out if binary else out.decode("utf-8", "replace").strip()


def info(text):
    return {k.strip(): v.strip() for k, v in re.findall(r"(?m)^(\w+)\s*=([^\r\n]*)", text)}


def stage(cfg):
    """Put the files of the last commit into staging/. Not a tempfile folder: Steam may be unable to read those."""
    target = HERE / "staging"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir()
    ini = git("show", "HEAD:./info.ini", binary=True).decode("utf-8-sig").replace("\r\n", "\n").rstrip("\n") + "\n"
    if cfg["item"].get("id"):
        ini += f"publishedFileId = {cfg['item']['id']}\n"
    (target / "info.ini").write_text(ini, "utf-8", newline="\n")
    dll = info(ini)["name"] + ".dll"
    (target / dll).write_bytes(git("show", f"HEAD:./{dll}", binary=True))
    (target / "preview.png").write_bytes(git("show", "HEAD:./publish/images/preview.png", binary=True))
    return target


def markup_problems(text, label):
    stack = []
    for close, tag in re.findall(r"\[(/?)([a-z0-9]+)(?:=[^\]]*)?\]", text):
        if tag not in ("h1", "h2", "b", "i", "list", "table", "tr", "th", "td", "url", "img"):
            return [f"{label}: unknown Steam markup [{close}{tag}]"]
        if not close:
            stack.append(tag)
        elif not stack or stack.pop() != tag:
            return [f"{label}: [/{tag}] does not match the tag opened before it"]
    return [f"{label}: [{stack[-1]}] is never closed"] if stack else []


def check(cfg, parts, folder, langs):
    p = []
    if "content" in parts:
        dirty = [l for l in git("status", "--porcelain", "--", ".").splitlines() if not l.endswith("publish/item.json")]
        if dirty:
            p.append("content: uncommitted changes, which would be left out: " + ", ".join(l[3:] for l in dirty))
        m = info((folder / "info.ini").read_text("utf-8"))
        p += [f"content: info.ini has no {key}" for key in ("name", "displayName", "description", "version", "tags") if not m.get(key)]
        if [t.strip() for t in m.get("tags", "").split(",")] != cfg["tags"]:
            p.append(f"content: info.ini needs tags = {', '.join(cfg['tags'])}")
        if m.get("version", "?") not in cfg["changenote"]:
            p.append(f"content: changenote.txt does not mention version {m.get('version')}")
        source = git("log", "-1", "--format=%ct", "--", "*.cs", "Build.ps1")
        if int(git("log", "-1", "--format=%ct", "--", "*.dll") or 0) < int(source or 0):
            p.append("content: the DLL was committed before the newest source, run Build.ps1")
    if "tags" in parts:
        p += [f"tags: '{t}' is not offered by this Workshop" for t in cfg["tags"] if t not in TAGS]
    if "thumbnail" in parts:
        p += [f"{f.name}: missing or not under 1 MB" for f in (THUMBNAIL, *(HERE / "images" / n for n in PICTURES))
              if not f.exists() or f.stat().st_size >= IMAGE_MAX]
    urls = image_urls(cfg, sample=True)
    links = lambda t: sorted(re.findall(r"https?://[^\]\s\[]+", t))
    english = i18n.build("english", urls)[1]
    for lang in (("english",) if "description" in parts else ()) + (tuple(langs) if "translations" in parts else ()):
        title, text = i18n.build(lang, urls)
        if len(text.encode("utf-8")) > DESCRIPTION_MAX:
            p.append(f"{lang}: longer than {DESCRIPTION_MAX} bytes")
        if not title or len(title.encode("utf-8")) > TITLE_MAX:
            p.append(f"{lang}: no usable title")
        if links(text) != links(english):
            p.append(f"{lang}: other links than the English page")
        p += markup_problems(text, lang)
    return p


# --- Steam

class StringArray(ctypes.Structure):
    _fields_ = [("strings", ctypes.POINTER(ctypes.c_char_p)), ("count", ctypes.c_int32)]


class CreateResult(ctypes.Structure):   # CreateItemResult_t
    callback = 3403
    _fields_ = [("result", ctypes.c_int32), ("item", ctypes.c_uint64), ("needs_agreement", ctypes.c_bool)]


class SubmitResult(ctypes.Structure):   # SubmitItemUpdateResult_t
    callback = 3404
    _fields_ = [("result", ctypes.c_int32), ("needs_agreement", ctypes.c_bool), ("item", ctypes.c_uint64)]


class QueryResult(ctypes.Structure):    # SteamUGCQueryCompleted_t
    callback = 3401
    _fields_ = [("query", ctypes.c_uint64), ("result", ctypes.c_int32), ("returned", ctypes.c_uint32), ("total", ctypes.c_uint32),
                ("cached", ctypes.c_bool), ("cursor", ctypes.c_char * 256)]


def bind():
    """Load the game's Steamworks library and declare the functions used. Connects to nothing."""
    dll = ctypes.CDLL(str(LIBRARY))
    P, S, I, U32, U64, B = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_uint32, ctypes.c_uint64, ctypes.c_bool
    for name, result, args in (
            ("InitFlat", I, [S]), ("Shutdown", None, []), ("RunCallbacks", None, []),
            ("SteamUGC_v020", P, []), ("SteamUtils_v010", P, []),
            ("ISteamUtils_IsAPICallCompleted", B, [P, U64, ctypes.POINTER(B)]),
            ("ISteamUtils_GetAPICallResult", B, [P, U64, P, I, I, ctypes.POINTER(B)]),
            ("ISteamUGC_CreateItem", U64, [P, U32, I]), ("ISteamUGC_StartItemUpdate", U64, [P, U32, U64]),
            ("ISteamUGC_SetItemUpdateLanguage", B, [P, U64, S]), ("ISteamUGC_SetItemTitle", B, [P, U64, S]),
            ("ISteamUGC_SetItemDescription", B, [P, U64, S]), ("ISteamUGC_SetItemVisibility", B, [P, U64, I]),
            ("ISteamUGC_SetItemTags", B, [P, U64, ctypes.POINTER(StringArray), B]), ("ISteamUGC_SetItemContent", B, [P, U64, S]),
            ("ISteamUGC_SetItemPreview", B, [P, U64, S]), ("ISteamUGC_AddItemPreviewFile", B, [P, U64, S, I]),
            ("ISteamUGC_SubmitItemUpdate", U64, [P, U64, S]),
            ("ISteamUGC_CreateQueryUGCDetailsRequest", U64, [P, ctypes.POINTER(U64), U32]),
            ("ISteamUGC_SetReturnAdditionalPreviews", B, [P, U64, B]), ("ISteamUGC_SendQueryUGCRequest", U64, [P, U64]),
            ("ISteamUGC_GetQueryUGCNumAdditionalPreviews", U32, [P, U64, U32]),
            ("ISteamUGC_GetQueryUGCAdditionalPreview", B, [P, U64, U32, U32, P, U32, P, U32, ctypes.POINTER(I)]),
            ("ISteamUGC_ReleaseQueryUGCRequest", B, [P, U64])):
        fn = getattr(dll, "SteamAPI_" + name)
        fn.restype, fn.argtypes = result, args
    return dll


class Steam:
    def __init__(self, dll):
        os.environ["SteamAppId"] = os.environ["SteamGameId"] = str(APP_ID)
        self.dll = dll
        error = ctypes.create_string_buffer(1024)
        if dll.SteamAPI_InitFlat(error) != 0:
            raise Stop("Could not connect to Steam: " + error.value.decode("utf-8", "replace"))
        self.ugc, self.utils = dll.SteamAPI_SteamUGC_v020(), dll.SteamAPI_SteamUtils_v010()

    def call(self, name, *args):
        return getattr(self.dll, "SteamAPI_ISteamUGC_" + name)(self.ugc, *args)

    def wait(self, call, kind):
        """Wait for Steam's answer to a request."""
        failed, deadline = ctypes.c_bool(False), time.time() + 600
        while not self.dll.SteamAPI_ISteamUtils_IsAPICallCompleted(self.utils, call, ctypes.byref(failed)):
            if time.time() > deadline:
                raise Stop("No answer from Steam in 10 minutes. Check the Workshop page before trying again.")
            self.dll.SteamAPI_RunCallbacks()
            time.sleep(0.1)
        r = kind()
        ok = self.dll.SteamAPI_ISteamUtils_GetAPICallResult(self.utils, call, ctypes.byref(r), ctypes.sizeof(r), kind.callback, ctypes.byref(failed))
        if not ok or failed.value or r.result != 1:
            raise Stop(f"Steam reported an error (EResult {r.result}). Check the Workshop page before trying again.")
        if getattr(r, "needs_agreement", False):
            print("  Steam asks you to accept the Workshop agreement: https://steamcommunity.com/sharedfiles/workshoplegalagreement")
        return r

    def update(self, item_id, values, note=None):
        """One update: values is a list of (function, arguments...)."""
        handle = self.call("StartItemUpdate", APP_ID, item_id)
        for name, *args in values:
            if not self.call(name, handle, *args):
                raise Stop(f"Steam refused {name}. This step was not submitted.")
        self.wait(self.call("SubmitItemUpdate", handle, note.encode("utf-8") if note else None), SubmitResult)

    def gallery(self, item_id):
        """Addresses of the item's gallery pictures, in order."""
        query = self.call("CreateQueryUGCDetailsRequest", (ctypes.c_uint64 * 1)(item_id), 1)
        try:
            self.call("SetReturnAdditionalPreviews", query, True)
            self.wait(self.call("SendQueryUGCRequest", query), QueryResult)
            out = []
            for n in range(self.call("GetQueryUGCNumAdditionalPreviews", query, 0)):
                url, name, kind = ctypes.create_string_buffer(1024), ctypes.create_string_buffer(1024), ctypes.c_int()
                if self.call("GetQueryUGCAdditionalPreview", query, 0, n, url, 1024, name, 1024, ctypes.byref(kind)):
                    out.append((re.split(r"[\\/]", name.value.decode("utf-8", "replace"))[-1], url.value.decode()))
            return out
        finally:
            self.call("ReleaseQueryUGCRequest", query)


def tag_array(tags):
    values = (ctypes.c_char_p * len(tags))(*[t.encode() for t in tags])
    return ctypes.byref(StringArray(values, len(values)))


def check_online(urls):
    for name, url in urls.items():
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                start = r.read(6)
        except OSError as e:
            raise Stop(f"{name} cannot be opened at {url} ({e}). The page was not changed.")
        if start[:3] != b"GIF":
            raise Stop(f"{name} is no longer a GIF at {url}. The page was not changed.")


def write_pages(steam, cfg, parts, langs):
    urls = image_urls(cfg)
    check_online(urls)
    todo = (("english",) if "description" in parts else ()) + (tuple(langs) if "translations" in parts else ())
    for n, lang in enumerate(todo, 1):
        title, text = i18n.build(lang, urls)
        steam.update(cfg["item"]["id"], [("SetItemUpdateLanguage", lang.encode()), ("SetItemTitle", title.encode("utf-8")),
                                         ("SetItemDescription", text.encode("utf-8"))])
        print(f"  {n:2}/{len(todo)}  {lang:10} {title}", flush=True)


def files(cfg, parts, folder):
    v = []
    if "tags" in parts:
        v.append(("SetItemTags", tag_array(cfg["tags"]), False))
    if "content" in parts:
        v.append(("SetItemContent", str(folder).encode("utf-8")))
    if "thumbnail" in parts:
        v.append(("SetItemPreview", str(THUMBNAIL).encode("utf-8")))
    return v


def release(steam, cfg):
    item = cfg["item"]
    if not item.get("id"):
        item["id"] = steam.wait(steam.call("CreateItem", APP_ID, 0), CreateResult).item
        save_item(item)
        print(f"  created item {item['id']}", flush=True)
    if not item.get("uploaded"):
        values = [("SetItemVisibility", PRIVATE), ("SetItemTitle", cfg["title"].encode("utf-8")), *files(cfg, PARTS, stage(cfg))]
        if not cfg["image_base"]:
            values += [("AddItemPreviewFile", str(HERE / "images" / name).encode("utf-8"), 0) for name in PICTURES]
        steam.update(item["id"], values, cfg["changenote"])
        item["uploaded"] = True
        save_item(item)
        print("  mod, thumbnail and pictures uploaded, item is private", flush=True)
    if not cfg["image_base"] and not item.get("images"):
        for _ in range(10):
            found = steam.gallery(item["id"])
            named = {name: url for name, url in found if name in PICTURES and url}
            if len(named) < len(PICTURES) and len(found) == len(PICTURES) and all(url for _, url in found):
                named = dict(zip(PICTURES, (url for _, url in found)))
            if len(named) == len(PICTURES):
                break
            time.sleep(3)
        else:
            raise Stop("Steam does not list the pictures yet. Run the same command again in a few minutes.")
        item["images"] = named
        save_item(item)
        print("  picture addresses received", flush=True)
    write_pages(steam, cfg, ("description", "translations"), LANGUAGES)


# --- local preview

def draw(cfg, problems, version):
    local = {name: f"../images/{name}" for name in PICTURES}
    pages = [(lang, *i18n.build(lang, local)) for lang in ("english", *LANGUAGES)]
    size = {lang: len(i18n.build(lang, image_urls(cfg, sample=True))[1].encode("utf-8")) for lang, *_ in pages}
    tabs = "".join(f'<button role=tab aria-selected={"false" if n else "true"}>{lang}</button>' for n, (lang, *_) in enumerate(pages))
    body = "".join(f'<section role=tabpanel{" hidden" if n else ""}><div class=title>{html.escape(title)}</div><p class=note>{size[lang]} of {DESCRIPTION_MAX} bytes</p>'
                   f"{steam_page.to_html(text)}</section>" for n, (lang, title, text) in enumerate(pages))
    others = "".join(f'<figure><img src="{f.name}"><figcaption>{f.stem}</figcaption></figure>' for f in sorted((HERE / "preview").glob("thumb-*")))
    blocked = "".join(f"<div class=blocked>Blocked: {html.escape(x)}</div>" for x in problems)
    return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Workshop preview</title>
<style>{steam_page.STYLE}nav{{flex-wrap:wrap}}figure{{margin:0;text-align:center;font-size:12px}}</style><main>
<p class=note>Local preview. An approximation of Steam's page, nothing was uploaded.</p>
<div class=top><figure><img src="../images/0-thumbnail.gif"><figcaption>thumb-b (selected)</figcaption></figure>{others}</div>
<div class=side>Tags: <span class=tag>{html.escape(', '.join(cfg['tags']))}</span><br>Version {html.escape(str(version))}{blocked}</div><br>
<nav role=tablist>{tabs}</nav>{body}</main>
<script>const b=[...document.querySelectorAll('nav button')],s=[...document.querySelectorAll('section')];
b.forEach((x,n)=>x.onclick=()=>b.forEach((y,m)=>{{y.setAttribute('aria-selected',m===n);s[m].hidden=m!==n}}));</script></html>"""


def confirm(text):
    if not sys.stdin.isatty():
        raise Stop("Nothing was uploaded. Run this in a terminal, where it can ask for confirmation.")
    print(text)
    try:
        answer = input("Type smart-camera to upload, anything else to cancel: ").strip()
    except EOFError:
        answer = ""
    if answer != "smart-camera":
        raise Stop("Cancelled. Nothing was uploaded.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("preview").add_argument("--open", action="store_true")
    sub.add_parser("release").add_argument("--dry-run", action="store_true")
    a = sub.add_parser("upload")
    a.add_argument("--only", required=True, help=", ".join(PARTS))
    a.add_argument("--lang", help="only these Steam languages, e.g. schinese,koreana")
    args = ap.parse_args()
    parts = tuple(x.strip() for x in args.only.split(",")) if args.command == "upload" else PARTS
    langs = tuple(x.strip() for x in args.lang.split(",")) if getattr(args, "lang", None) else LANGUAGES
    if set(parts) - set(PARTS) or set(langs) - set(LANGUAGES):
        raise Stop(f"--only takes: {', '.join(PARTS)}. --lang takes: {', '.join(LANGUAGES)}")
    cfg = load()
    item = cfg["item"]
    if args.command == "upload" and not item.get("id"):
        raise Stop("There is no Workshop item yet. Use release.")
    folder = stage(cfg)
    problems = check(cfg, parts, folder, langs)
    version = info((folder / "info.ini").read_text("utf-8")).get("version")
    bind()
    print(f"{cfg['title']} {version}, commit {git('rev-parse', '--short', 'HEAD')}, Workshop item {item.get('id', '(not created yet)')}")
    print("  files        " + ", ".join(f"{f.name} ({f.stat().st_size})" for f in sorted(folder.iterdir())))
    print("  tags         " + ", ".join(cfg["tags"]))
    print("  images       " + ", ".join(f"{f.name} ({f.stat().st_size})" for f in (THUMBNAIL, *(HERE / "images" / n for n in PICTURES))))
    print("  languages    english, " + ", ".join(langs))
    print("  Steam        library loaded, all functions found")
    for x in problems:
        print("  BLOCKED  " + x)
    if args.command == "preview":
        out = HERE / "preview" / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(draw(cfg, problems, version), "utf-8")
        print(f"  page         {out}\nPreview only. Nothing was uploaded.")
        if args.open:
            webbrowser.open(out.as_uri())
        return
    if problems:
        raise Stop("Nothing was uploaded. Fix the blocked items first.")
    if args.command == "release":
        print("\nSteps: " + ("use the existing item" if item.get("id") else "create a PRIVATE item") + ", upload mod, thumbnail and pictures, "
              f"get the picture addresses, write the page in {len(LANGUAGES) + 1} languages.")
        if args.dry_run:
            print("Dry run passed. Nothing was uploaded.")
            return
        confirm("The item stays private until you make it public on its Workshop page.")
    else:
        confirm(f"\nThis changes the Workshop page: {', '.join(parts)}")
    dll = bind()
    steam = Steam(dll)
    try:
        if args.command == "release":
            release(steam, cfg)
        else:
            values = files(cfg, parts, folder)
            if values:
                steam.update(item["id"], values, cfg["changenote"] if "content" in parts else None)
            if {"description", "translations"} & set(parts):
                write_pages(steam, cfg, parts, langs)
    finally:
        dll.SteamAPI_Shutdown()
    print(f"Done: https://steamcommunity.com/sharedfiles/filedetails/?id={item['id']}")


if __name__ == "__main__":
    try:
        main()
    except (Stop, OSError, subprocess.CalledProcessError) as e:
        sys.exit(f"STOPPED: {e}")
