import copy
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from build import ROOT, install, validate

spec = importlib.util.spec_from_file_location("refresh", SCRIPTS / "refresh-stars.py")
refresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(refresh)


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("src", "href"):
            if key in attrs:
                self.urls.append(attrs[key])


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "data/catalog.json").read_text(encoding="utf-8"))

    def test_source_pins_and_workflow_references(self):
        for edit in ("pin", "reference"):
            broken = copy.deepcopy(self.data)
            if edit == "pin":
                next(iter(broken["sources"].values()))["commit"] = "main"
            else:
                broken["kits"][0]["skills"].append("missing")
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                validate(broken)

    def test_grouped_install_contains_only_selected_skills(self):
        skills, _ = validate(self.data)
        kit = self.data["kits"][0]
        items = [skills[name] for name in kit["skills"]]
        commands = install(self.data, items).splitlines()
        self.assertEqual(len(commands), len({i["repo"] for i in items}))
        for repo in {i["repo"] for i in items}:
            pin = self.data["sources"][repo]["commit"]
            command = next(cmd for cmd in commands if f"{repo}@{pin}" in cmd)
            names = command.split(" --skill ")[1].split(" --agent ")[0].split()
            self.assertEqual(names, [i["id"] for i in items if i["repo"] == repo])

    def test_local_routes_assets_and_fragments(self):
        pages = {}
        for file in [ROOT/"index.html", ROOT/"directory.html", *(ROOT/"workflows").glob("*.html")]:
            parsed = PageLinks()
            parsed.feed(file.read_text(encoding="utf-8"))
            self.assertEqual(len(parsed.ids), len(set(parsed.ids)), file)
            pages[file] = parsed
        for file, page in pages.items():
            for link in page.urls:
                url = urlsplit(link)
                if url.scheme or url.netloc:
                    continue
                dest = (file.parent / unquote(url.path)).resolve() if url.path else file
                self.assertTrue(dest.is_file(), (file, link))
                if url.fragment:
                    self.assertIn(url.fragment, pages[dest].ids, (file, link))

    def test_directory_refresh_is_complete_or_preserves_original(self):
        original = (ROOT/"directory.html").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder)/"directory.html"
            page.write_text(original, encoding="utf-8")
            with patch.object(refresh, "PAGE", page), patch.object(refresh, "get_token", return_value=None):
                with patch.object(refresh, "api", side_effect=OSError("offline")), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                    refresh.main()
                self.assertEqual(page.read_text(encoding="utf-8"), original)
                with patch.object(refresh, "api", return_value={"stargazers_count": 0}), redirect_stdout(io.StringIO()):
                    refresh.main()
                updated = page.read_text(encoding="utf-8")
                self.assertEqual(updated.count('<span class="num">0</span>'), 118)
                self.assertEqual(updated.count('style="width:17px"'), 118)
