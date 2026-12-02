"""Archive clean tracked source; reject environment files and private artifacts."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import subprocess
import tarfile


ROOT = Path(__file__).resolve().parents[2]
CONTENTS = ("README.md", "src", "deploy", "docs/status-and-plan.md", "docs/pilot-acceptance.md")


def check_member(member):
    path = PurePosixPath(member.name)
    if path.is_absolute() or ".." in path.parts or member.issym() or member.islnk():
        raise ValueError("Unsafe archive path or link")
    if any(part in {".git", "node_modules", ".venv", "__pycache__", ".next"} for part in path.parts):
        raise ValueError("Archive contains a generated or private directory")
    if any((part.startswith(".env") or part.endswith(".env") or ".env." in part)
           and not part.endswith((".example", ".template")) for part in path.parts):
        raise ValueError("Archive contains an environment file")
    if path.suffix.lower() in {".pem", ".key", ".p12", ".pfx"}:
        raise ValueError("Archive contains a potential private key file")
    if not member.isfile() and not member.isdir():
        raise ValueError("Archive contains a non-regular file")


def prepare(root, output):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args])

    if git("status", "--porcelain", "--untracked-files=no").strip():
        raise ValueError("Commit the reviewed source before preparing a release")
    sha = git("rev-parse", "HEAD").decode().strip()
    tree = git("rev-parse", "HEAD^{tree}").decode().strip()
    archive = git("archive", "--format=tar", "HEAD", "--", *CONTENTS)
    files = []
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as opened:
        for member in opened:
            check_member(member)
            if member.isfile():
                content = opened.extractfile(member).read()
                files.append({"path": member.name, "sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)})
    output.mkdir(parents=True, exist_ok=False)
    name = f"watmatch-source-{sha}.tar.gz"
    (output / name).write_bytes(gzip.compress(archive, mtime=0))
    metadata = {
        "commit": sha, "tree": tree, "kind": "tracked-source-only",
        "deployment": "not performed",
        "target_build_required": True,
        "limits": ["No dependencies or configured browser build included", "No real identity or shared database acceptance established"],
        "files": files,
    }
    (output / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n")
    names = (name, "manifest.json")
    (output / "SHA256SUMS").write_text("".join(f"{hashlib.sha256((output / item).read_bytes()).hexdigest()}  {item}\n" for item in names))
    print(f"Prepared {sha}: {len(files)} tracked source files. Target build and deployment remain separate.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New directory outside the source checkout")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("Output must be outside the source checkout")
    prepare(ROOT, args.output)
