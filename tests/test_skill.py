"""Offline checks. All sample packages are synthetic and temporary."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "xixing-dafa"
TOOL = SKILL / "scripts" / "inspect_skills.py"
PACK = ROOT / "tools" / "package_skill.py"
sys.path.insert(0, str(TOOL.parent))
import inspect_skills as inspector

SAMPLE = "---\nname: research\ndescription: >-\n  Analyze papers\n  and compare results.\n---\n# Reading\nUse supplied data.\n"


def run(script, *args, stdin=None):
    return subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), *map(str, args)],
                          capture_output=True, text=True, input=stdin, encoding="utf-8")


class SkillTests(unittest.TestCase):
    def setUp(self):
        ctx = tempfile.TemporaryDirectory()
        self.addCleanup(ctx.cleanup)
        self.tmp = Path(ctx.name).resolve()
        self.skill = self.tmp / "research"
        self.skill.mkdir()
        self.entry = self.skill / "SKILL.md"
        self.entry.write_text(SAMPLE, encoding="utf8")

    def test_file_and_paste(self):
        r = run(TOOL, "scan", self.entry, "-", "--json", stdin=SAMPLE)
        self.assertEqual(r.returncode, 0, r.stderr)
        rows = json.loads(r.stdout)["skills"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["description"], "Analyze papers and compare results.")
        self.assertEqual(set(rows[1]["flags"]), {"same-name", "same-body"})

    def test_no_inference_from_similar_names(self):
        other = SAMPLE.replace("research", "research-design").replace("supplied", "public")
        r = run(TOOL, "scan", self.tmp, "-", "--json", stdin=other)
        self.assertFalse(any(s["flags"] for s in json.loads(r.stdout)["skills"]))

    def test_zip_read_only(self):
        z = self.tmp / "example.zip"
        with zipfile.ZipFile(z, "w") as f:
            f.writestr("pack/library/SKILL.md", SAMPLE)
            f.writestr("pack/library/agents/openai.yaml", "policy:\n  allow_implicit_invocation: false\n")
            f.writestr("pack/library/scripts/install.py", "raise RuntimeError('do not run')")
        result = inspector.scan(str(z), [])
        self.assertEqual(result[0]["manual_hint"], ["codex"])
        self.assertFalse((self.tmp / "pack").exists())

    def test_zip_links_are_skipped(self):
        stream = io.BytesIO()
        link = zipfile.ZipInfo("alias/SKILL.md")
        link.create_system = 3
        link.external_attr = 0o120777 << 16
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr(link, "../real/SKILL.md")
            z.writestr("real/SKILL.md", SAMPLE)
        notes = []
        rows = inspector.archive("example", stream, notes=notes)
        self.assertEqual([r["entry"] for r in rows], ["real/SKILL.md"])
        self.assertEqual(len(notes), 1)

    def test_no_path_escape(self):
        with self.assertRaises(ValueError):
            stream = io.BytesIO()
            with zipfile.ZipFile(stream, "w") as f:
                f.writestr("../outside/SKILL.md", SAMPLE)
            inspector.archive("test", stream)

    def test_repo_subtree(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("source-sha/a/SKILL.md", SAMPLE)
            z.writestr("source-sha/b/SKILL.md", SAMPLE)
        stream.seek(0)
        with patch.object(inspector, "urlopen", return_value=stream) as fetch:
            rows = inspector.scan("https://github.com/example/project/tree/main/b", [])
            self.assertEqual([r["entry"] for r in rows], ["b/SKILL.md"])
            self.assertEqual(fetch.call_args[0][0].full_url, "https://codeload.github.com/example/project/zip/main")

    def test_branch(self):
        url, prefix = inspector.github_source("https://github.com/example/project/blob/feat/v2/a/SKILL.md", "feat/v2")
        self.assertEqual(prefix, "a/SKILL.md")
        self.assertTrue(url.endswith("/zip/feat/v2"))

    def test_reject_unknown_host_and_credentials(self):
        for url in ["https://example.org/x/y", "https://user@github.com/x/y", "https://github.com/x/y?token=example"]:
            with self.assertRaises(ValueError):
                inspector.github_source(url, None)

    def test_missing_source_does_not_hide_good_input(self):
        r = run(TOOL, "scan", self.tmp / "absent", self.entry, "--json")
        self.assertNotEqual(r.returncode, 0)
        data = json.loads(r.stdout)
        self.assertTrue(data["errors"])
        self.assertEqual(len(data["skills"]), 1)

    def test_nested_entry(self):
        child = self.skill / "unwanted" / "SKILL.md"
        child.parent.mkdir()
        child.write_text(SAMPLE, encoding="utf8")
        self.assertIn("nested-entry", inspector.check(self.skill))

    def test_broken_then_fixed_reference(self):
        self.entry.write_text(SAMPLE + "[Read](ref%20one.md#start)\n", encoding="utf8")
        self.assertTrue(inspector.check(self.skill))
        (self.skill / "ref one.md").write_text("# Start", encoding="utf8")
        self.assertEqual(inspector.check(self.skill), [])

    def test_packages(self):
        for host in ("portable", "codex", "claude"):
            path = self.tmp / (host + ".zip")
            r = run(PACK, "--host", host, "--zip", path)
            self.assertEqual(r.returncode, 0, r.stderr)
            rows = inspector.scan(str(path), [])
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["manual_hint"], [] if host == "portable" else [host])
            with zipfile.ZipFile(path) as z:
                self.assertIn("xixing-dafa/scripts/inspect_skills.py", z.namelist())
                self.assertIn("xixing-dafa/LICENSE", z.namelist())
                self.assertFalse(any("__pycache__" in n for n in z.namelist()))

    def test_install_twice_does_not_overwrite(self):
        r = run(PACK, "--host", "codex", "--install", self.tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        installed = self.tmp / "xixing-dafa"
        self.assertEqual(inspector.check(installed), [])
        keep = installed / "SKILL.md"
        keep.write_text("personal edit", encoding="utf8")
        r = run(PACK, "--host", "codex", "--install", self.tmp)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(keep.read_text(encoding="utf8"), "personal edit")

    def test_real_skill(self):
        self.assertEqual(inspector.check(SKILL), [])
        self.assertEqual(inspector.scan(str(SKILL), [])[0]["manual_hint"], ["codex"])


if __name__ == "__main__":
    unittest.main()
