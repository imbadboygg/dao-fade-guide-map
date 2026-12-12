"""Offline checks for the static Fade Guide Map, with no browser dependency."""

import ast
import base64
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
LAYOUTS = {"lak510d", "lak511d", "lak512d", "lak513d", "lak514d", "oth001d"}
STATS = {"力量": 4, "灵巧": 4, "意志": 4, "魔力": 2, "机智": 5, "体质": 2}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.resources = []
        self.links = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.links[attrs.get("href")] = attrs
        elif tag == "script" and "src" in attrs:
            self.resources.append(self.get_starttag_text())
        else:
            for name in ("src", "href", "xlink:href", "srcset"):
                value = (attrs.get(name) or "").strip()
                if value and not value.startswith(("data:", "#")):
                    self.resources.append(self.get_starttag_text())

    def handle_data(self, data):
        if self.lasttag == "script" and data.strip():
            self.scripts.append(data)


def declaration(script, name):
    match = re.search(rf"^\s*const\s+{name}\s*=\s*(.*?);\s*$", script, re.M | re.S)
    if not match:
        raise AssertionError(f"Missing declaration for {name}")
    return match[1]


def literal(script, name):
    # MAPS and MASTER_FLOW are literal objects with unquoted identifier keys.
    # Keep quoted strings intact and never execute JavaScript to read the data.
    source = declaration(script, name)
    quoted = re.sub(
        r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|([a-zA-Z_]\w*)\s*(?=:)""",
        lambda m: repr(m[1]) if m[1] else m[0],
        source,
    )
    return ast.literal_eval(quoted)


class FadeMapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = PageParser()
        cls.page.feed(HTML)
        cls.page.close()
        cls.script = "\n".join(cls.page.scripts)

    def test_standalone_page(self):
        self.assertFalse(self.page.resources, self.page.resources)
        self.assertNotRegex(HTML, r"""(?i)@import\b|url\(\s*['"]?\s*(?:https?:)?//""")

    def test_public_copy(self):
        self.assertNotRegex(HTML, r"(?i)C:[\\/]Users[\\/]|C:[\\/]dsh|OneDrive|你(?:的)?电脑里")
        for url in (
            "https://www.nexusmods.com/dragonage/mods/7142",
            "https://github.com/imbadboygg/dao-fade-guide-map",
        ):
            link = self.page.links[url]
            self.assertEqual(link.get("target"), "_blank")
            self.assertTrue({"noopener", "noreferrer"} <= set(link.get("rel", "").split()))

    def test_map_images(self):
        images = json.loads(declaration(self.script, "MAP_IMAGES"))
        self.assertEqual(set(images), LAYOUTS)
        for layout, image in images.items():
            with self.subTest(layout=layout):
                prefix, data = image["src"].split(",", 1)
                self.assertEqual(prefix, "data:image/jpeg;base64")
                raw = base64.b64decode(data, validate=True)
                self.assertTrue(raw.startswith(b"\xff\xd8") and raw.endswith(b"\xff\xd9"))
                self.assertGreater(image["w"], 0)
                self.assertGreater(image["h"], 0)

    def test_permanent_stats(self):
        maps = literal(self.script, "MAPS")
        stats = Counter(
            node["stat"] for area in maps.values()
            for node in area["nodes"] if node["type"] == "stat"
        )
        self.assertEqual(sum(stats.values()), 21)
        self.assertEqual(stats, STATS)

    def test_master_flow(self):
        maps = literal(self.script, "MAPS")
        flow = literal(self.script, "MASTER_FLOW")
        self.assertCountEqual([area["layout"] for area in maps.values()], LAYOUTS)
        expected = []
        for key, area in maps.items():
            self.assertEqual(area["id"], key)
            nodes = {node["id"] for node in area["nodes"]}
            self.assertEqual(len(nodes), len(area["nodes"]), key)
            for link in area["links"]:
                self.assertIn(link["from"], nodes)
                self.assertIn(link["to"], nodes)
            for route in area["passes"]:
                expected.append((key, route["id"]))
                steps = area["steps"][route["id"]]
                self.assertTrue(steps)
                for step in steps:
                    self.assertIn(step["node"], nodes, key)
        self.assertEqual(len(flow), 10)
        self.assertCountEqual([(item["map"], item["pass"]) for item in flow], expected)

    @unittest.skipUnless(shutil.which("node"), "Node.js is unavailable")
    def test_javascript_syntax(self):
        self.assertTrue(self.page.scripts)
        for script in self.page.scripts:
            result = subprocess.run(
                ["node", "--check"], input=script, encoding="utf-8", capture_output=True
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_readme_links(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        links = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", readme)
        preview = "docs/web_preview.jpg"
        for image in (preview, "docs/mod_minimap_mages.jpg", "docs/mod_minimap_darkspawn.jpg"):
            self.assertIn(image, links)
        for link in links:
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path:
                continue
            path = Path(unquote(url.path))
            with self.subTest(link=link):
                self.assertFalse(path.is_absolute() or ".." in path.parts)
                parent = ROOT
                for component in path.parts:
                    names = {p.name for p in parent.iterdir()}
                    if (link == preview and component == path.name
                            and component.casefold() not in {n.casefold() for n in names}):
                        break  # The host generates this one screenshot after handoff.
                    self.assertIn(component, names)
                    parent /= component
                else:
                    self.assertTrue(parent.is_file())


if __name__ == "__main__":
    unittest.main()
