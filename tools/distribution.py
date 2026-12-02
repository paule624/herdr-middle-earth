"""Middle-earth: the cast of compagnie.py, each character as its parts (body, skin, hair, beard,
headgear, cloak, item...), and each one's trade on the map.
"""
from grille import hx


# ------------------------------------------------------------------ the cast
SKIN = {"clair": "#f3cfa6", "hale": "#d9a477", "pale": "#f6e2cf"}
C = lambda **k: {key: hx(v) for key, v in k.items()}   # noqa: E731

CAST = {
    "gandalf": dict(body="robe", skin="clair", hair=("long", "#d9d9dc"), beard=("wizard", "#e8e8ea"), hat=("wizard", "#8a8d96"),
                    robe="#8a8d96", item=("staff", "#7a5230", "#e8f4ff"), pipe=True),
    "aragorn": dict(body="human", skin="hale", hair=("shoulder", "#3a281c"), beard=("stubble", "#5a4030"), tunic="#4a3a2c",
                    cloak=("#3f4a3a", False), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", item=("sword", "#c8ccd4", "#6b4a2a")),
    "legolas": dict(body="human", girth=-1, skin="pale", hair=("long", "#ecd27a"), ears=True, tunic="#5f8a3e", cloak=("#4a6a32", False),
                    pants="#5a4a32", boots="#4a3a26", belt="#6b4a2a", item=("bow", "#8a5a2e")),
    "gimli": dict(body="dwarf", skin="hale", hair=("short", "#b8481e"), beard=("dwarf", "#c4512a"), hat=("helm", "#9a9aa2"),
                  tunic="#7a7a84", cloak=None, pants="#5a4030", boots="#3a2a1c", belt="#6b4a2a", item=("axe", "#b8bcc4", "#6b4a2a")),
    "frodon": dict(body="hobbit", girth=-1, skin="clair", hair=("curly", "#3e2818"), tunic="#ece4cc", vest="#6a8a4a", cloak=("#5f7a48", True),
                   pants="#6b5235", belt="#5a4030", item=("sword", "#dfe8f4", "#6b4a2a"), ring=True),
    "sam": dict(body="hobbit", girth=1, skin="hale", hair=("curly", "#a8743a"), tunic="#ece4cc", vest="#b0602a", cloak=None,
                pants="#6b5235", belt="#5a4030", item=("spade", "#9a9aa2", "#7a5230"), pack=True),
    "boromir": dict(body="human", girth=1, skin="hale", hair=("shoulder", "#7a4a24"), beard=("short", "#7a4a24"), tunic="#8a2a24",
                    cloak=("#4a3424", False), pants="#3a2a22", boots="#2a1e16", belt="#6b4a2a", item=("sword", "#c8ccd4", "#6b4a2a"),
                    shield="#7a2a24", horn=True),
    "merry": dict(body="hobbit", skin="clair", hair=("curly", "#7a4a22"), tunic="#ece4cc", vest="#c9a03a", cloak=("#5a6a3a", False),
                  pants="#6b5235", belt="#5a4030", item=("sword", "#dfe8f4", "#6b4a2a")),
    "pippin": dict(body="hobbit", tall=-1, girth=-1, skin="clair", hair=("curly", "#b88a4a"), tunic="#ece4cc", vest="#2e2e36", cloak=("#26262c", False),
                   pants="#3a3a42", belt="#5a4030", item=("sword", "#dfe8f4", "#6b4a2a"), tree=True),
    "galadriel": dict(body="gown", girth=-1, skin="pale", hair=("waist", "#f2d27a"), ears=True, robe="#f2f0ea", circlet="#e8eef8",
                      item=("light",)),
    "elrond": dict(body="robe", skin="clair", hair=("long", "#2a1e18"), ears=True, robe="#7a2a3a", circlet="#d4a017",
                   item=("light",)),
    "arwen": dict(body="gown", skin="pale", hair=("waist", "#241a16"), ears=True, robe="#4a5a8a", circlet="#dfe8f4",
                  item=("light",)),
    "bilbon": dict(body="hobbit", girth=1, skin="clair", hair=("curly", "#b8b0a4"), tunic="#ece4cc", vest="#a8302a", cloak=None,
                   pants="#6b5235", belt="#5a4030", item=("book", "#7a3a22"), pipe=True),
    "eowyn": dict(body="gown", girth=-1, skin="clair", hair=("waist", "#ecd27a"), robe="#e8e4d8", trim="#4a7a3a",
                  item=("sword", "#c8ccd4", "#6b4a2a"), shield="#3f6a3a"),
    "faramir": dict(body="human", skin="hale", hair=("short", "#6a4a2a"), beard=("stubble", "#7a5a3a"), tunic="#3f5a2e",
                    cloak=("#4a6a3a", True), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", item=("bow", "#7a5230")),
    "theoden": dict(body="human", skin="hale", hair=("shoulder", "#bdb8ae"), beard=("short", "#cfcac0"), tunic="#3a5a2a",
                    cloak=("#8a6a2a", False), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", circlet="#d4a017",
                    item=("sword", "#d0d4dc", "#d4a017")),
    "thorin": dict(body="dwarf", skin="hale", hair=("shoulder", "#1e1a1a"), beard=("dwarf-short", "#2a2424"), tunic="#2e4a7a",
                   cloak=("#2a3a5a", False), pants="#3a2a22", boots="#2a1e16", belt="#6b4a2a", item=("axe", "#c8ccd4", "#3a2a22")),
    "saroumane": dict(body="robe", skin="pale", hair=("long", "#f0f0f2"), beard=("wizard", "#f4f4f6"), robe="#ececf0",
                      item=("staff", "#2a2a30", "#ffffff")),
    "radagast": dict(body="robe", skin="hale", hair=("long", "#8a7a6a"), beard=("wizard", "#a89a8a"), hat=("wizard", "#6a4e2e"),
                     robe="#6a4e2e", item=("staff", "#5a3a20", "#a8e07a"), bird=True),
    "eomer": dict(body="human", skin="hale", hair=("shoulder", "#b8843a"), beard=("short", "#9a6a2a"), tunic="#4a6a3a",
                  cloak=("#3a4a2a", False), pants="#3a3028", boots="#2a1e16", belt="#6b4a2a", hat=("helmet", "#b8bcc4"),
                  item=("sword", "#c8ccd4", "#6b4a2a")),
    "haldir": dict(body="human", skin="pale", hair=("long", "#e2d6b0"), ears=True, tunic="#7a8478", cloak=("#8a948a", False),
                   pants="#5a5a52", boots="#3a3a32", belt="#6b4a2a", item=("bow", "#8a6a3a")),
    "balin": dict(body="dwarf", skin="hale", hair=("short", "#e6e6e8"), beard=("dwarf", "#f0f0f2"), hat=("hood", "#8a2a24"),
                  tunic="#8a2a24", cloak=None, pants="#5a4030", boots="#3a2a1c", belt="#6b4a2a", item=("axe", "#b8bcc4", "#6b4a2a")),
    "glorfindel": dict(body="human", skin="pale", hair=("long", "#f4d860"), ears=True, tunic="#f0ece0", cloak=("#e0c870", False),
                       pants="#d8d0c0", boots="#a89870", belt="#d4a017", item=("sword", "#f0f4fa", "#d4a017")),
    "celeborn": dict(body="robe", skin="pale", hair=("long", "#e4e8ee"), ears=True, robe="#9aa2b0", circlet="#e8eef8",
                     item=("light",)),
}


# each one's trade (what it does for commands and thinking), chosen so its gesture fits
TRADE = {
    "gandalf": "palantir", "saroumane": "palantir", "radagast": "champ", "elrond": "palantir", "galadriel": "palantir",
    "arwen": "palantir", "celeborn": "palantir", "bilbon": "palantir", "sam": "champ",
    "gimli": "mine", "thorin": "mine", "balin": "mine",
}
for _cid in CAST:
    TRADE.setdefault(_cid, "chasse")     # swords and bows: drill at a target
