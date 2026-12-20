"""Build or install a fresh Xixing Dafa package. No network or overwrite."""
import argparse
from pathlib import Path
import stat
import zipfile

NAME = "xixing-dafa"
SOURCE = Path(__file__).resolve().parents[1] / "skills" / NAME


def bundle(host):
    if host not in {"portable", "codex", "claude"}:
        raise ValueError("Unknown host")
    for p in sorted(SOURCE.rglob("*")):
        rel = p.relative_to(SOURCE)
        if "__pycache__" in rel.parts or p.suffix in {".pyc", ".pyo"}:
            continue
        info = p.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise ValueError("Linked file: %s" % rel)
        if not p.is_file():
            continue
        key = rel.as_posix()
        if key.startswith("agents/") and host != "codex":
            continue
        if key not in ("SKILL.md", "agents/openai.yaml", "scripts/inspect_skills.py") and not (
                rel.parts[0] == "references" and p.suffix == ".md"):
            raise ValueError("Unexpected file in package: %s" % rel)
        b = p.read_bytes()
        if host == "claude" and key == "SKILL.md":
            text = b.decode("utf-8").replace("\r\n", "\n")
            if not text.startswith("---\nname: xixing-dafa\n"):
                raise ValueError("Unexpected skill header")
            b = text.replace("---\n", "---\ndisable-model-invocation: true\n", 1).encode()
        yield key, b


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--host", required=True, choices=["codex", "claude", "portable"])
    dest = cli.add_mutually_exclusive_group(required=True)
    dest.add_argument("--install", type=Path, metavar="SKILLS_DIRECTORY")
    dest.add_argument("--zip", type=Path, metavar="NEW_ZIP")
    args = cli.parse_args()
    payload = dict(bundle(args.host))
    payload["LICENSE"] = (SOURCE.parents[1] / "LICENSE").read_bytes()
    if "SKILL.md" not in payload or (args.host == "codex" and "agents/openai.yaml" not in payload):
        cli.error("Incomplete package")
    if args.zip:
        with zipfile.ZipFile(args.zip, "x", compression=zipfile.ZIP_DEFLATED) as archive:
            for path, data in payload.items():
                archive.writestr(NAME + "/" + path, data)
        print(args.zip)
        return
    target = args.install.expanduser() / NAME
    if target.exists() or target.is_symlink():
        cli.error("Destination already exists. Review the existing version first.")
    target.mkdir(parents=True, exist_ok=False)
    # Register the entry only after all its resources are in place.
    for key in sorted(payload, key=lambda k: k == "SKILL.md"):
        path = target / key
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open("xb") as f:
            f.write(payload[key])
    print(target)


if __name__ == "__main__":
    main()
