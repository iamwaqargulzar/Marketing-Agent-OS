"""Exercise a single clean install with synthetic inputs, no provider credentials."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstalledLibraryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.project = Path(cls.tmp.name) / "example project"
        subprocess.run([sys.executable, str(ROOT / "scripts/install.py"), "--project", str(cls.project)],
                       check=True, stdout=subprocess.DEVNULL)
        cls.skills = cls.project / ".agents/skills"
        cls.router = cls.skills / "marketing-os"
        cls.tool = cls.router / "scripts/library.py"
        cls.records = json.loads((cls.router / "references/runtime.json").read_text(encoding="utf-8"))

    def invoke(self, *args, stdin=None, code=0, tempdir=None):
        # Never forward actual provider variables to test CLIs.
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP") if k in os.environ}
        env.update(HOME=str(self.project), USERPROFILE=str(self.project), PYTHONUTF8="1")
        if tempdir:
            env["TMPDIR"] = str(tempdir)
        result = subprocess.run([sys.executable, str(self.tool), *args], cwd=self.project, env=env,
                                input=stdin, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout[:500])
        return result.stdout

    def test_standalone_zip(self):
        archive = self.project / "installer.zip"
        destination = self.project / "from zip"
        subprocess.run([sys.executable, str(ROOT / "scripts/build_installer.py"), "--output", str(archive)],
                       check=True, stdout=subprocess.DEVNULL)
        command = [sys.executable, str(archive), "--project", str(destination)]
        result = subprocess.run([*command, "--with-runtime-deps", "--dry-run"], check=True,
                                text=True, capture_output=True)
        self.assertEqual(result.stdout.count("Prepare optional environment"), 3)
        self.assertFalse(destination.exists())
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL)
        installed = destination / ".agents/skills"
        self.assertEqual(len(list(installed.glob("*/SKILL.md"))), 244)
        for path in self.skills.rglob("*"):
            if path.is_file():
                self.assertEqual(path.read_bytes(), (installed / path.relative_to(self.skills)).read_bytes(), path)

    def test_one_install_and_inventory(self):
        self.assertEqual(len(list(self.skills.glob("*/SKILL.md"))), 244)
        self.assertEqual(len(list((self.router / "references/agents").glob("*.md"))), 25)
        self.assertEqual(set(self.records), {"source-a", "source-b", "source-c", "source-d", "seo-v2", "marketing-v2"})
        self.assertEqual(self.invoke("verify").count("files OK"), 6)
        self.assertEqual(len(self.invoke("list", "source-d", "--tools", "--find", "tools/clis/").splitlines()), 71)
        self.assertIn("marketing", self.invoke("read", "source-a", "commands/auto.md").lower())
        self.assertIn("seo-publish", self.invoke("read", "source-b", "skills/seo-publish/SKILL.md"))
        self.assertIn("copywriting", self.invoke("read", "marketing-v2", "skills/copywriting/SKILL.md"))
        self.assertIn("scripts/webapp/app.py", self.invoke("list", "source-c", "--tools"))
        self.assertIn("scripts/moz_api.py", self.invoke("list", "seo-v2", "--tools"))

    def test_preserved_archives_and_command_paths(self):
        paths = {}
        for source, record in self.records.items():
            path = self.router / "assets" / (source + ".tar.bz2")
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), record["sha256"])
            with tarfile.open(path) as archive:
                paths[source] = set(archive.getnames())
                self.assertEqual(len(paths[source]), record["file_count"])
                if "tree_sha256" in record:
                    digest = hashlib.sha256()
                    for member in archive:
                        data = member.linkname.encode() if member.issym() else archive.extractfile(member).read()
                        digest.update(member.name.encode() + b"\0" + data + b"\0")
                    self.assertEqual(digest.hexdigest(), record["tree_sha256"])
        for name in ("seo-ahrefs", "seo-profound", "seo-seranking"):
            self.assertIn("seo-v2/extensions/", (self.skills / name / "SKILL.md").read_text(encoding="utf-8"))
        for path in self.skills.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("scripts/--extension", text, path)
            for source, tool in re.findall(r"library\.py run --approved ([a-z0-9-]+) ([\w./-]+)", text):
                self.assertIn(tool, paths[source], path)
            for relative in re.findall(r'\b(?:python3?|node) ["\x27]?((?:scripts/|tools/clis/)[\w./-]+\.(?:py|mjs|js))\b', text):
                folder = self.skills / path.relative_to(self.skills).parts[0]
                self.assertTrue((folder / relative).is_file(), f"{path}: {relative}")

    def test_approval_paths_and_integrity(self):
        self.invoke("run", "source-a", "scripts/registry-events.py", "init", code=2)
        self.assertFalse((self.project / "memory").exists())
        self.invoke("read", "source-b", "../../VERSION", code=2)
        self.invoke("run", "--approved", "source-a", "README.md", code=2)
        self.invoke("export", "--approved", "source-c", str(self.project), code=2)
        path = self.router / "assets/source-c.tar.bz2"
        original = path.read_bytes()
        try:
            path.write_bytes(original + b"invalid")
            self.invoke("verify", "source-c", code=2)
        finally:
            path.write_bytes(original)

    def test_registry_and_dashboard(self):
        summary = json.loads(self.invoke("run", "--approved", "source-a", "scripts/registry-events.py", "pending"))
        self.assertEqual(len(summary["registries"]), 7)
        self.assertTrue(all(r["pending"] == 0 for r in summary["registries"].values()))
        self.invoke("run", "--approved", "source-a", "scripts/skill-dashboard.py", "--out", "dashboard.html")
        self.assertIn("<html", (self.project / "dashboard.html").read_text(encoding="utf-8").lower())

    def test_organic_overlap_and_product_comparison(self):
        rows = [{"keyword": keyword, "urls": [f"https://example.com/{n}" for n in range(10)]}
                for keyword in ("first", "second")]
        result = self.invoke("run", "--approved", "source-b", "scripts/serp_overlap.py", "-",
                             stdin=json.dumps({"serps": rows}))
        self.assertEqual(json.loads(result)["pairs"][0]["score"], 10)
        product = self.project / "catalog fixture.csv"
        product.write_text("Product,Brand,Price (EUR)\nOne,Example,20\nTwo,Example,30\n", encoding="utf-8")
        result = self.invoke("run", "--approved", "source-b", "scripts/product_matrix.py", product.name)
        self.assertIn("One", result)
        self.assertIn("Two", result)
        self.invoke("run", "--approved", "source-b", "scripts/serp_overlap.py", "-", stdin="{}", code=2)

    def test_geo_and_retained_clients(self):
        for provider in ("profound", "seranking"):
            result = self.invoke("run", "--approved", "seo-v2",
                                 f"extensions/{provider}/scripts/{provider}_api.py", "--help")
            self.assertIn("usage", result.lower())
        self.assertIn("Usage", self.invoke("run", "--approved", "source-c", "scripts/citability_scorer.py", code=1))

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_node_tools_offline(self):
        result = self.invoke("run", "--approved", "source-d", "tools/clis/tapline.js", "credits", "--dry-run")
        self.assertTrue(json.loads(result)["_dry_run"])
        (self.project / "screen.txt").write_text("Find your next trip", encoding="utf-8")
        result = self.invoke("run", "--approved", "source-d", "skills/cro/scripts/screen-counts.mjs", "screen.txt")
        self.assertIn("4 words", result)
        (self.project / "robots.txt").write_text("User-agent: GPTBot\nDisallow: /\n", encoding="utf-8")
        result = self.invoke("run", "--approved", "source-d", "skills/ai-seo/scripts/check-ai-crawlers.mjs",
                             "example.org", "--robots-file", "robots.txt", "--bots", "GPTBot", "--json")
        self.assertIn("GPTBot", result)
        self.assertIn("disallow", result.lower())
        if os.name == "posix":
            alias = Path(self.tmp.name) / "linked directory"
            alias.symlink_to(self.project, target_is_directory=True)
            args = ["example.org", "--robots-file", "robots.txt", "--bots", "GPTBot", "--json"]
            linked = self.invoke("run", "--approved", "source-d", "skills/ai-seo/scripts/check-ai-crawlers.mjs",
                                 *args, tempdir=alias)
            self.assertEqual(json.loads(linked), json.loads(result))
            script = alias / ".agents/skills/ai-seo/scripts/check-ai-crawlers.mjs"
            direct = subprocess.check_output(["node", str(script), *args], cwd=self.project, text=True)
            self.assertEqual(json.loads(direct), json.loads(result))


if __name__ == "__main__":
    unittest.main()
