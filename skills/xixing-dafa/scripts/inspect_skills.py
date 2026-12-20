#!/usr/bin/env python3
"""Read-only discovery and focused package checks, Python 3.9+. No source execution."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import sys
from urllib.parse import urlsplit, unquote, quote
from urllib.request import Request, urlopen
import zipfile

LIMIT = 2 * 1024 * 1024
ARCHIVE = 96 * 1024 * 1024
SKIP = {".git", ".hg", ".svn", "__pycache__", "__MACOSX", ".venv", "venv",
        "node_modules", ".tox", ".cache", ".pytest_cache"}
POLICY = "agents/openai.yaml"


def linked(p):
    info = p.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 1024)


def read_bytes(f, limit=LIMIT):
    b = f.read(limit + 1)
    if len(b) > limit:
        raise ValueError("Input over %d MiB limit. Narrow the source." % (limit // 1048576))
    return b


def decode(b):
    return b.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")


def read_local(p):
    if linked(p) or not p.is_file():
        raise ValueError("Expected a regular file: %s" % p)
    with p.open("rb") as f:
        return decode(read_bytes(f))


def parse(t):
    """Read common scalar metadata only. The host is authoritative for YAML."""
    match = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", t, re.S)
    if not match:
        return {}, t
    meta = {}
    lines = match.group(1).splitlines()
    for i, line in enumerate(lines):
        pair = re.match(r"^([A-Za-z0-9_-]+):[ \t]*(.*)$", line)
        if not pair:
            continue
        key, val = pair.groups()
        val = val.strip()
        if val in (">", "|", ">-", "|-", ">+", "|+", ""):
            parts = []
            for s in lines[i + 1:]:
                if s and not s[0].isspace():
                    break
                parts.append(s.strip())
            val = " ".join(parts)
        elif val.startswith('"'):
            try:
                val = json.JSONDecoder().raw_decode(val)[0]
            except ValueError:
                pass
        elif val.startswith("'") and val.endswith("'"):
            val = val[1:-1].replace("''", "'")
        else:
            val = val.split(" #", 1)[0].strip()
        meta[key] = val.strip()
    return meta, t[match.end():]


def describe(src, entry, t, policy="", files=None):
    meta, body = parse(t)
    manual = []
    if re.search(r"(?m)^[ \t]+allow_implicit_invocation:[ \t]*false(?:[ \t#]|$)", policy):
        manual.append("codex")
    if meta.get("disable-model-invocation", "").lower() == "true":
        manual.append("claude")
    flags = []
    for key in ("name", "description"):
        if not meta.get(key):
            flags.append("missing-or-unsupported-" + key)
    if not body.strip():
        flags.append("empty-body")
    if meta.get("user-invocable", "").lower() == "false":
        flags.append("claude-hidden-from-user")
    if any(path.endswith("/SKILL.md") for path in files or []):
        flags.append("nested-entry")
    return {"source": src, "entry": entry, "name": meta.get("name", ""),
            "description": meta.get("description", ""), "manual_hint": manual,
            "lines": len(body.splitlines()), "flags": flags,
            "body_sha256": hashlib.sha256(body.strip().encode()).hexdigest() if body.strip() else None}


def local_files(root, notes):
    found = set()
    def on_error(e):
        notes.append("Unreadable: %s" % e.filename)
    for base, dirs, files in os.walk(root, topdown=True, followlinks=False, onerror=on_error):
        b = Path(base)
        keep = []
        for n in sorted(dirs):
            if n in SKIP:
                continue
            p = b / n
            if linked(p):
                notes.append("Skipped linked folder: %s" % p)
            else:
                keep.append(n)
        dirs[:] = keep
        for n in files:
            p = b / n
            if linked(p):
                notes.append("Skipped linked file: %s" % p)
            elif p.is_file():
                found.add(p.relative_to(root).as_posix())
    return found


def gather(src, files, read, prefix=""):
    rows = []
    for entry in sorted(files):
        if PurePosixPath(entry).name != "SKILL.md":
            continue
        base = entry[:-len("SKILL.md")]
        if prefix and not (entry == prefix or entry.startswith(prefix + "/")):
            continue
        policy = base + POLICY
        row = describe(src, entry, read(entry), read(policy) if policy in files else "")
        if any(k.startswith(base) and k != entry and k.endswith("/SKILL.md") for k in files):
            row["flags"].append("nested-entry")
        rows.append(row)
    return rows


def archive(src, data, prefix="", github=False, notes=None):
    with zipfile.ZipFile(data) as z:
        parts = {}
        if len(z.infolist()) > 50000:
            raise ValueError("Too many archive entries")
        for info in z.infolist():
            n = info.filename.replace("\\", "/")
            path = PurePosixPath(n)
            if (n.startswith("/") or ".." in path.parts or re.match(r"^[A-Za-z]:", n)):
                raise ValueError("Archive contains an unsafe path")
            if stat.S_ISLNK(info.external_attr >> 16):
                if notes is not None and (not prefix or "/".join(path.parts[1:]).startswith(prefix + "/")):
                    notes.append("Skipped archive link: %s" % n)
                continue
            if info.is_dir() or set(path.parts) & SKIP:
                continue
            key = "/".join(path.parts[1:] if github else path.parts)
            if not key:
                continue
            if key in parts:
                raise ValueError("Duplicate archive member")
            parts[key] = info
        total = 0
        def read(n):
            nonlocal total
            total += parts[n].file_size
            if total > 16 * LIMIT:
                raise ValueError("Too much metadata. Narrow the source.")
            with z.open(parts[n]) as stream:
                return decode(read_bytes(stream))
        return gather(src, parts, read, prefix)


def github_source(url, override):
    u = urlsplit(url)
    bits = [unquote(s) for s in u.path.strip("/").split("/")]
    if (u.scheme != "https" or u.netloc.lower() != "github.com" or len(bits) < 2
            or u.query or any(not s or s in (".", "..") or "/" in s or "\\" in s for s in bits)):
        raise ValueError("Use https://github.com/OWNER/REPO[/tree/REF/path] without credentials or query")
    owner, repo = bits[:2]
    repo = repo.removesuffix(".git")
    if not all(re.fullmatch(r"[\w.-]+", s, re.ASCII) and s not in (".", "..") for s in (owner, repo)):
        raise ValueError("Invalid GitHub owner/repo")
    rest = bits[2:]
    prefix = ""
    ref = override or "HEAD"
    if rest:
        if len(rest) < 2 or rest[0] not in ("tree", "blob"):
            raise ValueError("Expected a repository, tree or blob URL")
        ref = override or rest[1]
        tail = "/".join(rest[1:])
        if tail != ref and not tail.startswith(ref + "/"):
            raise ValueError("--ref must match the URL")
        prefix = tail[len(ref):].strip("/")
    if any(seg in ("", ".", "..") for seg in ref.split("/")) or not re.fullmatch(r"[\w./-]+", ref):
        raise ValueError("Invalid ref")
    address = "https://codeload.github.com/%s/%s/zip/%s" % (owner, repo, quote(ref, safe="/"))
    return address, prefix


def scan(src, notes, ref=None):
    if src == "-":
        return [describe("stdin", "SKILL.md", decode(read_bytes(sys.stdin.buffer)))]
    if "://" in src:
        url, prefix = github_source(src, ref)
        with urlopen(Request(url, headers={"User-Agent": "xixing-dafa-readonly"}), timeout=25) as f:
            data = read_bytes(f, ARCHIVE)
        return archive(src, io.BytesIO(data), prefix, True, notes)
    p = Path(src).expanduser().absolute()
    if linked(p) or p.resolve() != p:
        raise ValueError("Linked or indirect root. Review and specify the real path")
    if p.is_dir():
        files = local_files(p, notes)
        return gather(str(p), files, lambda n: read_local(p / n))
    if p.is_file() and p.suffix.lower() == ".zip":
        return archive(str(p), p, notes=notes)
    if p.is_file() and p.suffix.lower() == ".md":
        policy = p.parent / POLICY
        extra = ""
        if p.name == "SKILL.md" and policy.is_file() and policy.resolve() == policy:
            extra = read_local(policy)
        return [describe(str(p), p.name, read_local(p), extra)]
    raise ValueError("Expected directory, Markdown, ZIP, GitHub URL or -")


def check(root):
    root = Path(root).expanduser().absolute()
    if not root.is_dir() or linked(root) or root.resolve() != root:
        raise ValueError("Use one real candidate directory")
    notes = []
    files = local_files(root, notes)
    if "SKILL.md" not in files:
        return notes + ["Missing root SKILL.md"]
    t = read_local(root / "SKILL.md")
    row = describe(str(root), "SKILL.md", t, files=files)
    notes.extend(row["flags"])
    if row["name"] != root.name:
        notes.append("Name differs from folder")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["name"]) or len(row["name"]) > 64:
        notes.append("Check portable name")
    if len(row["description"]) > 1024:
        notes.append("Check description length")
    if "<" in row["description"] or ">" in row["description"]:
        notes.append("Check angle brackets in description")
    for key in sorted(files):
        if not key.endswith(".md"):
            continue
        content = read_local(root / key)
        body = re.sub(r"(?ms)^ {0,3}(```|~~~).*?^ {0,3}\1[ \t]*$", "", content)
        for m in re.finditer(r"\]\((?:<([^>\n]+)>|([^\s)]+))(?:\s+\"[^\"]*\")?\)", body):
            target = unquote((m.group(1) or m.group(2)).split("#", 1)[0].split("?", 1)[0])
            if not target or re.match(r"^[A-Za-z][\w+.-]*://|^(mailto|data):", target):
                continue
            dest = posixpath.normpath(posixpath.join(posixpath.dirname(key), target.replace("\\", "/")))
            if dest == ".." or dest.startswith(("../", "/")) or re.match("^[A-Za-z]:", dest):
                notes.append("%s: outside package %s" % (key, target))
            elif dest not in files and not any(k.startswith(dest + "/") for k in files):
                notes.append("%s: unresolved %s" % (key, target))
    return notes


def plain(s):
    return "".join(c if c.isprintable() else " " for c in str(s))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("scan", help="List skill entry metadata, never install")
    cmd.add_argument("sources", nargs="+")
    cmd.add_argument("--json", action="store_true")
    cmd.add_argument("--ref", help="Git ref for URL inputs, including branch names with slashes")
    sub.add_parser("check", help="Inspect one local candidate").add_argument("root")
    args = parser.parse_args()
    if args.command == "check":
        issues = check(args.root)
        for issue in issues:
            print(plain(issue))
        if not issues:
            print("OK: one entry, basic metadata and ordinary local Markdown links")
        return int(bool(issues))
    rows, notes, errors = [], [], []
    for i, src in enumerate(args.sources, 1):
        try:
            part = scan(src, notes, args.ref)
            if not part:
                errors.append("Source %d: no SKILL.md" % i)
            rows.extend(part)
        except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
            errors.append("Source %d (%s): %s" % (i, type(exc).__name__, plain(exc)))
    for attr, label in (("name", "same-name"), ("body_sha256", "same-body")):
        counts = {}
        for row in rows:
            value = row[attr]
            if value:
                counts[value] = counts.get(value, 0) + 1
        for row in rows:
            if counts.get(row[attr], 0) > 1:
                row["flags"].append(label)
    if args.json:
        print(json.dumps(dict(skills=rows, notes=notes, errors=errors), ensure_ascii=False, indent=2))
    else:
        for i, row in enumerate(rows, 1):
            print(i, plain(row["name"] or "?"), str(row["lines"]) + "L",
                  ",".join(row["manual_hint"]) or "-", ",".join(row["flags"]) or "-",
                  plain(row["source"]), plain(row["entry"]), plain(row["description"])[:110], sep="\t")
        for note in notes + errors:
            print(plain(note), file=sys.stderr)
    return 2 if errors else 0


if __name__ == "__main__":
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(plain(exc))
