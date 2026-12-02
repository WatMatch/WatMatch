"""Exercise archive safety and checksum generation in a temporary Git repository."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("prepare_release", Path(__file__).resolve().parents[1] / "ci/prepare_release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseBundleTests(unittest.TestCase):
    def test_rejects_environment_files_and_links(self):
        for name in ("src/client/.env.local", "src/backend/.env", "deploy/backend.env", "deploy/frontend.env.production",
                     "src/key.pem", "../outside", "/absolute", "src/.venv/bin/python"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                release.check_member(tarfile.TarInfo(name))
        link = tarfile.TarInfo("src/link")
        link.type = tarfile.SYMTYPE
        with self.assertRaises(ValueError):
            release.check_member(link)
        release.check_member(tarfile.TarInfo("deploy/templates/backend.env.example"))

    def test_archive_uses_tracked_files_and_verifiable_checksums(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "source"
            root.mkdir()
            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL)
            git("init", "-q")
            for name in ("README.md", "src/app.py", "deploy/README.md", "docs/status-and-plan.md", "docs/pilot-acceptance.md"):
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_text("reviewed source\n")
            git("add", ".")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")
            (root / "src/.env").write_text("UNTRACKED=must-not-be-archived\n")
            output = Path(directory) / "bundle"
            release.prepare(root, output)
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(manifest["commit"], git("rev-parse", "HEAD").decode().strip())
            self.assertEqual(len(manifest["files"]), 5)
            self.assertTrue(manifest["target_build_required"])
            for line in (output / "SHA256SUMS").read_text().splitlines():
                digest, name = line.split("  ")
                self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), digest)
            with tarfile.open(next(output.glob("*.tar.gz"))) as archive:
                self.assertNotIn("src/.env", archive.getnames())
            (root / "README.md").write_text("unreviewed change")
            with self.assertRaises(ValueError):
                release.prepare(root, Path(directory) / "dirty")


if __name__ == "__main__":
    unittest.main()
