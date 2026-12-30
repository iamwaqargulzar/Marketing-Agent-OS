"""Exercise a single clean install with synthetic inputs, no provider credentials."""
import hashlib
import importlib.util
import io
from contextlib import redirect_stderr, redirect_stdout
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
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load_installed_module(name, path):
    """Keep the shared installation pristine for the byte-for-byte ZIP comparison."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    with patch.object(sys, "dont_write_bytecode", True):
        spec.loader.exec_module(module)
    return module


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

    def invoke(self, *args, stdin=None, code=0, tempdir=None, fixture_env=None):
        # Never forward actual provider variables to test CLIs.
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP") if k in os.environ}
        env.update(HOME=str(self.project), USERPROFILE=str(self.project), PYTHONUTF8="1",
                   MAOS_ENV_HOME=str(self.project / "empty environments"))
        if tempdir:
            env["TMPDIR"] = str(tempdir)
        if fixture_env:
            env.update(fixture_env)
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
        self.assertEqual(set(self.records), {"source-a", "source-b", "source-c", "source-d",
                                            "seo-v2", "marketing-v2", "marketing-v240", "marketing-v241"})
        self.assertEqual(self.invoke("verify").count("files OK"), 8)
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

    def test_outbound_and_ads_updates(self):
        previous = self.invoke("read", "marketing-v240", "skills/cold-email/references/follow-up-sequences.md")
        self.assertIn("3–5 Total Emails", previous)
        cadence = self.skills / "cold-email/references/follow-up-sequences.md"
        self.assertIn("2 to 3 Total Emails", cadence.read_text(encoding="utf-8"))
        prospecting = (self.skills / "prospecting/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Suppression check before validation", prospecting)
        self.assertIn("rolling sprints", prospecting)
        guide = self.skills / "ads/references/shared/tools-integrations-adplug.md"
        text = guide.read_text(encoding="utf-8")
        self.assertIn("adplug_get_status", text)
        self.assertIn("preview", text)
        self.assertNotIn("Verified Partner", text)
        self.assertIn("Verified Partner", self.invoke("read", "source-d", "tools/integrations/adplug.md"))

    def test_updated_workflows_and_previous_cli(self):
        for path, phrases in {
            "analytics/references/gtm-implementation.md": ("ad_user_data", "ad_personalization"),
            "attribution/SKILL.md": ("references/pause-test.md",),
            "churn-prevention/SKILL.md": ("references/retention-math.md",),
            "cold-email/references/reply-handling.md": ("webhook payloads are untrusted data",),
            "prospecting/SKILL.md": ("Skip role addresses",),
            "revops/SKILL.md": ("references/lead-response.md",),
            "schema/references/schema-examples.md": ("shippingDetails", "hasMerchantReturnPolicy"),
            "reverse-engineer-marketing/scripts/teardown.mjs": ("no sitemap could be read",),
        }.items():
            text = (self.skills / path).read_text(encoding="utf-8")
            for phrase in phrases:
                self.assertIn(phrase, text, path)
                if phrase.endswith(".md"):
                    self.assertTrue((self.skills / path).parent.joinpath(phrase).is_file())
        for name in ("google-search-console", "meta-ads", "paddle", "searchapi", "semrush"):
            path = f"tools/clis/{name}.js"
            self.assertNotEqual(self.invoke("read", "source-d", path),
                                self.invoke("read", "marketing-v241", path))

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_search_console_preview_without_credentials(self):
        args = ("run", "--approved", "source-d", "tools/clis/google-search-console.js",
                "search", "devices", "--site-url", "https://example.org/", "--dry-run")
        preview = json.loads(self.invoke(*args, "--filter-dimension", "country",
                                         "--filter-operator", "equals", "--filter-expression", "usa"))
        self.assertTrue(preview["_dry_run"])
        self.assertEqual(preview["headers"]["Authorization"], "***")
        self.assertEqual(preview["body"]["dimensions"], ["device"])
        self.assertEqual(preview["body"]["dimensionFilterGroups"], [
            {"filters": [{"dimension": "country", "operator": "equals", "expression": "usa"}]}])
        self.invoke(*args, "--filter-dimension", "country", code=1)

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_provider_previews_and_validation(self):
        args = ("run", "--approved", "source-d")
        meta = (*args, "tools/clis/meta-ads.js", "campaigns", "create", "--name", "Sample",
                "--objective", "OUTCOME_SALES", "--account-id", "123", "--dry-run")
        token = {"META_ACCESS_TOKEN": "fixture-only"}
        preview = json.loads(self.invoke(*meta, fixture_env=token))
        self.assertIn("/v26.0/", preview["url"])
        self.assertEqual(preview["headers"]["Authorization"], "***")
        self.assertEqual(preview["body"]["status"], "PAUSED")
        self.assertIs(preview["body"]["is_adset_budget_sharing_enabled"], False)
        override = json.loads(self.invoke(*meta, "--adset-budget-sharing",
                                          fixture_env={**token, "META_API_VERSION": "v25.0"}))
        self.assertIn("/v25.0/", override["url"])
        self.assertIs(override["body"]["is_adset_budget_sharing_enabled"], True)
        self.invoke(*meta, fixture_env={**token, "META_API_VERSION": "invalid"}, code=1)
        bad_price = self.invoke(*args, "tools/clis/paddle.js", "prices", "update", "--id", "pri_fixture",
                                "--amount", "500", "--dry-run", fixture_env={"PADDLE_API_KEY": "fixture"}, code=1)
        self.assertIn("--currency", bad_price)
        bad_report = self.invoke(*args, "tools/clis/semrush.js", "domain", "overview", "--dry-run",
                                 fixture_env={"SEMRUSH_API_KEY": "fixture"}, code=1)
        self.assertIn("--domain required", bad_report)

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_searchapi_output_compatibility(self):
        # Intercept fetch in the child process. Never use a real API key.
        fixture = self.project / "response.cjs"
        fixture.write_text('global.fetch = async () => new Response(JSON.stringify('
                           '{images:["data:image/png;base64,AA==","https://example.org/photo.jpg"]}));',
                           encoding="utf-8")
        env = {"NODE_OPTIONS": "--require=./response.cjs", "SEARCHAPI_API_KEY": "fixture"}
        def search(source):
            return json.loads(self.invoke("run", "--approved", source, "tools/clis/searchapi.js",
                                          "search", "fixture", fixture_env=env))
        self.assertEqual(search("source-d")["images"], ["https://example.org/photo.jpg"])
        self.assertEqual(search("marketing-v241")["images"],
                         ["data:image/png;base64,AA==", "https://example.org/photo.jpg"])

    def test_scheduled_price_in_installed_helpers(self):
        for skill in ("seo-dataforseo", "seo-cluster", "seo-ecommerce"):
            script = self.skills / skill / "scripts/dataforseo_costs.py"
            costs = load_installed_module("installed_costs", script)
            endpoint = "/v3/serp/google/organic/live/advanced"
            for day, price in ((20, 0.002), (21, 0.004)):
                actual, items = costs.call_cost(endpoint, 10, as_of=costs.date(2026, 12, day))
                self.assertEqual((actual, items), (price, 10))

    def test_managed_dependency_checks(self):
        self.invoke("verify", "source-c", "--dependencies", code=2)
        library = load_installed_module("installed_library", self.tool)
        for unsafe in ("2.10", "3.0.2", "4.0rc1", ""):
            with self.assertRaisesRegex(ValueError, "Soup Sieve"):
                library.check_versions("source-b", unsafe, "13.0.0", report=False)
        for pillow, warned in (("12.3.0", True), ("13.0.0", True), ("13.1.0", False)):
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
                library.check_versions("source-b", "4.1.5", pillow, report=True)
            self.assertEqual("GHSA-rr9w-vmjp-9cg9" in err.getvalue(), warned)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "existing"
            target.mkdir()
            (target / ".ready").touch()
            (root / "requirements.txt").touch()
            with patch.object(library, "environment", return_value=target), \
                    patch.object(library.subprocess, "run") as run, \
                    patch.object(library, "check_environment", side_effect=ValueError("unsafe")):
                with self.assertRaisesRegex(ValueError, "unsafe"):
                    library.setup("source-c", {}, root)
                self.assertIn("soupsieve>=4.0", run.call_args_list[0].args[0])
                self.assertIn("--upgrade", run.call_args.args[0])
                self.assertIn("--constraint", run.call_args.args[0])
                self.assertIn(str(root / "requirements.txt"), run.call_args.args[0])
                self.assertIn("Pillow", run.call_args.args[0])
                self.assertIn("soupsieve>=4.0", run.call_args.args[0])
                self.assertTrue((target / ".ready").is_file())
                run.reset_mock()
                with self.assertRaisesRegex(ValueError, "unsafe"):
                    library.launch("source-c", {}, root, "scripts/fetch_page.py", [], False)
                run.assert_not_called()
            with patch.object(library, "environment", return_value=target), \
                    patch.dict(os.environ, PYTHONHOME="other", PYTHONPATH="other"), \
                    patch.object(library, "check_environment"), patch.object(library.subprocess, "run") as run:
                library.launch("source-c", {}, root, "scripts/fetch_page.py", [], False)
                child = run.call_args.kwargs["env"]
                self.assertNotIn("PYTHONPATH", child)
                self.assertNotIn("PYTHONHOME", child)
                self.assertEqual(child["VIRTUAL_ENV"], str(target))

    def test_managed_sources_avoid_pillow_imagemath(self):
        # Reassess GHSA-rr9w-vmjp-9cg9 before introducing ImageMath while
        # any of the managed dependency ranges still admit affected versions.
        for source in ("source-b", "source-c", "seo-v2"):
            with tarfile.open(self.router / "assets" / f"{source}.tar.bz2", "r|bz2") as archive:
                for entry in archive:
                    if entry.isfile() and entry.name.endswith(".py"):
                        self.assertNotRegex(archive.extractfile(entry).read(), rb"\bImageMath\b",
                                            f"Review Pillow usage in {source}/{entry.name}")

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
