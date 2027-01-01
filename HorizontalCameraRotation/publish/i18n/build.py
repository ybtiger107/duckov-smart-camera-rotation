"""Build the Workshop page of every language from template.txt and <language>.txt."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Steam language -> text file. Latin American Spanish uses the Spanish text.
LANGS = {"schinese": "schinese", "tchinese": "tchinese", "koreana": "koreana", "japanese": "japanese", "russian": "russian",
         "brazilian": "brazilian", "german": "german", "french": "french", "spanish": "spanish", "latam": "spanish"}
ITEM = "https://steamcommunity.com/sharedfiles/filedetails/?id="
CONST = {"URL_MODSETTING": ITEM + "3595729494", "URL_LEONON": ITEM + "3591182470"}
IMAGES = {"IMG_ALIGN": "1-align.gif", "IMG_TRACK": "2-track.gif", "IMG_FIGHT": "3-fight.gif"}


def strings(name):
    out = {}
    for line in (HERE / f"{name}.txt").read_text("utf-8").splitlines():
        if line.strip():
            key, value = line.split("=", 1)
            assert key not in out, f"{name}: {key} twice"
            out[key] = value
    return out


def build(lang, urls):
    """Return (title, page). urls maps an image file name to its address."""
    s = strings("english" if lang == "english" else LANGS[lang])
    v = {**s, **CONST, **{key: urls[name] for key, name in IMAGES.items()}}
    text = (HERE / "template.txt").read_text("utf-8")
    for _ in range(2):      # a text may contain a link place of its own
        text = re.sub(r"\{(\w+)\}", lambda m: v[m[1]], text)
    return s["title"], text.strip()
