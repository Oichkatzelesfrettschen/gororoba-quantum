"""Check every relative link and heading anchor in the tracked Markdown files.

A link target resolves against the linking file's directory (repo-root-relative
for a leading slash). The target has to be a tracked file or a directory that
holds tracked files, with `literature -> docs` normalized. A `#fragment` on a
Markdown target has to match a heading slug computed by GitHub's rules
(lowercase, drop characters other than letters, digits, underscore, hyphen and
space, spaces to hyphens; a slug already taken, by an earlier heading or an
earlier suffixed one, takes the first free -1, -2 of its own counter) or an
explicit `id=` / `name=` attribute of the target outside a code span. Links,
headings and attributes inside fenced or indented code blocks, inline code
spans and HTML comments do not count. Absolute URLs (any scheme) and fragments
on non-Markdown targets are out of scope.

Excluded trees (their bytes are captured vendor pages or retained records and
keep the links of their source):
  results/                                  retained audit records
  docs/notes/iqm/{docs,changelog}/          captured IQM documentation
  docs/notes/kaggle/{cli,site}/             captured Kaggle documentation
  docs/notes/open_quantum/{docs,site}/      captured Open Quantum pages
  docs/notes/packages/manual/               captured package manuals
  docs/notes/qbraid/docs/                   captured qBraid documentation
  docs/notes/quandela/perceval/             captured Perceval pages
  docs/notes/quantum_inspire/{cqasm-spec,releases,sdk,site}/  captured QI pages
  docs/notes/ibm_quantum/{processor-types,qpu-information,transpile,transpile-with-pass-managers,
    transpiler-stages,execute-dynamic-circuits,fractional-gates,stretch,qiskit-runtime-circuit-timing,
    repetition-rate-execution,calibration-jobs,estimate-job-run-time}.md   transcribed IBM documentation
  docs/local_source_cache/, docs/source_archives/  retained source copies
  docs/evidence/a5-exceptional-fibers/working/  retained working record, links kept as written

Relocated links (is_relocated_link): the README of a replay bundle keeps its bytes with the bundle, and its link to
a Rocq source that moved to gororoba-math still names proofs/NAME.v. A link from docs/evidence/BUNDLE/README.md,
where docs/evidence/BUNDLE/replay_rocq.sh is tracked, to an untracked proofs/NAME.v is accepted; the same target
from any other file is a broken link. The checker reads no other repository.

Plan links (is_pinned_plan_link): a plan file stands in docs/state/plans/open/ until it closes and in docs/state/plans/
afterwards, and the change that moves it updates the links to it. A document whose sha256 a plan holds as evidence keeps
its bytes, so its link to a plan is accepted while the plan stands in the other folder.

Usage:
  "$PYTHON" scripts/check_markdown_links.py [--root DIR]
  "$PYTHON" scripts/check_markdown_links.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

EXCLUDED_PREFIXES = (
    "results/",
    "docs/notes/iqm/docs/",
    "docs/notes/iqm/changelog/",
    "docs/notes/kaggle/cli/",
    "docs/notes/kaggle/site/",
    "docs/notes/open_quantum/docs/",
    "docs/notes/open_quantum/site/",
    "docs/notes/packages/manual/",
    "docs/notes/qbraid/docs/",
    "docs/notes/quandela/perceval/",
    "docs/notes/quantum_inspire/cqasm-spec/",
    "docs/notes/quantum_inspire/releases/",
    "docs/notes/quantum_inspire/sdk/",
    "docs/notes/quantum_inspire/site/",
    "docs/local_source_cache/",
    "docs/source_archives/",
    "docs/evidence/a5-exceptional-fibers/working/",
)
PLAN = re.compile(r"docs/state/plans/(open/)?([a-z0-9-]+\.json)")
RELOCATED_TARGET = re.compile(r"proofs/[A-Za-z0-9_]+\.v")
IBM_TRANSCRIPTIONS = (
    "calibration-jobs",
    "estimate-job-run-time",
    "execute-dynamic-circuits",
    "fractional-gates",
    "processor-types",
    "qiskit-runtime-circuit-timing",
    "qpu-information",
    "repetition-rate-execution",
    "stretch",
    "transpile",
    "transpile-with-pass-managers",
    "transpiler-stages",
)
EXCLUDED_PATTERNS = (re.compile(r"^docs/notes/ibm_quantum/(?:" + "|".join(IBM_TRANSCRIPTIONS) + r")\.md$"),)

FENCE_OPEN = re.compile(r"^(?:(`{3,})(?!.*`)|(~{3,}))")
FENCE_CLOSE = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*$")
LIST_ITEM = re.compile(r"^([-+*]|\d{1,9}[.)])(?:([ \t]+)(.?)|$)")
THEMATIC = re.compile(r"^([-*_])(?:[ \t]*\1){2,}[ \t]*$")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1")
INLINE_LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*(<[^>]*>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)")
REF_DEF = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*(<[^>]*>|\S+)")
REF_LABEL = re.compile(r"^ {0,3}\[(?!\^)([^\]]+)\]:")
REF_USE = re.compile(r"\[([^\]]*)\]\[([^\]]*)\]")
HTML_ATTR = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""")
ID_ATTR = re.compile(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""")
ATX = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$")
SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
# The first characters of a fence, heading, underline, rule or list item, beside the decimal digits of a numbered item.
BLOCK_STARTS = frozenset("`~#=-_*+")


def is_excluded(path: str) -> bool:
    return path.startswith(EXCLUDED_PREFIXES) or any(p.match(path) for p in EXCLUDED_PATTERNS)


def strip_comments(text: str) -> str:
    """Blank HTML comments, keeping their newlines, since GitHub renders neither links nor headings inside them."""
    if "<!--" not in text:
        return text
    return HTML_COMMENT.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def blank_inline(line: str) -> str:
    return INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line) if "`" in line else line


def strip_code(lines: list[str], inline: bool = True) -> list[str]:
    """Blank fenced and indented code blocks (and inline code spans when asked), keeping line numbers.

    Block structure follows CommonMark: `columns` holds the content column of each open list item, and a
    line's container column is the deepest one its indentation reaches. A line indented four or more past
    its container opens indented code unless it continues an open paragraph, which indented code cannot
    interrupt. A fence closes on a run of its own character at least as long with only whitespace after it,
    or when its list item ends.
    """
    out: list[str] = []
    fence = ""
    fence_column = code_column = 0
    in_code = paragraph = False
    columns: list[int] = []
    for line in lines:
        expanded = line.expandtabs(4)
        rest = expanded.lstrip(" ")
        indent = len(expanded) - len(rest)
        if fence:
            if rest and indent < fence_column:
                fence = ""
            else:
                close = FENCE_CLOSE.match(expanded[fence_column:])
                if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= len(fence):
                    fence = ""
                out.append("")
                continue
        if not rest:
            paragraph = False
            out.append("")
            continue
        base = max((c for c in columns if c <= indent), default=0) if columns else 0
        if in_code:
            if indent >= code_column + 4:
                out.append("")
                continue
            in_code = False
        if indent - base >= 4:
            if not paragraph:
                columns = [c for c in columns if c <= indent]
                in_code, code_column = True, base
                out.append("")
                continue
        elif rest[0] not in BLOCK_STARTS and not rest[0].isdecimal():
            if not paragraph:
                columns = [c for c in columns if c <= indent]
                paragraph = True
        else:
            opener = FENCE_OPEN.match(rest)
            item = None if THEMATIC.match(rest) else LIST_ITEM.match(rest)
            block = opener or item or THEMATIC.match(rest) or ATX.match(rest) or (paragraph and SETEXT.match(rest))
            if block or not paragraph:
                columns = [c for c in columns if c <= indent]
            if opener:
                fence, fence_column, paragraph = opener.group(1) or opener.group(2), base, False
                out.append("")
                continue
            if item:
                spaces = len(item.group(2) or "")
                width = spaces if 1 <= spaces <= 4 and item.group(3) else 1
                columns.append(indent + len(item.group(1)) + width)
                paragraph = bool(item.group(3))
            else:
                paragraph = not block
        out.append(blank_inline(line) if inline else line)
    return out


def label_key(label: str) -> str:
    return " ".join(label.lower().split())


def heading_text(raw: str, labels: frozenset[str] = frozenset()) -> str:
    """The text GitHub slugs for a heading; labels holds the reference labels the document defines."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", raw)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    # A reference link renders as its text only where a definition names its label; a tag such as [E][I] stays literal.
    text = REF_USE.sub(lambda m: m.group(1) if label_key(m.group(2) or m.group(1)) in labels else m.group(0), text)
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("`", "").replace("*", "")
    return re.sub(r"(?<!\w)_|_(?!\w)", "", text).strip()


def slugify(text: str) -> str:
    kept = []
    for char in text.lower():
        if char in "-_ " or unicodedata.category(char)[0] in "LN" or unicodedata.category(char) == "Mn":
            kept.append(char)
    return "".join(kept).replace(" ", "-")


def anchors_of(text: str) -> set[str]:
    """Return heading slugs and explicit id/name attributes of one Markdown document."""
    lines = strip_code(text.split("\n"), inline=False)
    lines = strip_comments("\n".join(lines)).split("\n")
    counters: Counter[str] = Counter()
    found: set[str] = set()
    labels = frozenset(label_key(ref.group(1)) for ref in map(REF_LABEL.match, lines) if ref)

    def add(heading: str) -> None:
        base = slug = slugify(heading_text(heading, labels))
        while slug in found:
            counters[base] += 1
            slug = f"{base}-{counters[base]}"
        found.add(slug)

    for index, line in enumerate(lines):
        atx = ATX.match(line)
        if atx:
            add(atx.group(2))
        elif index and SETEXT.match(line) and lines[index - 1].strip() and not ATX.match(lines[index - 1]):
            previous = lines[index - 1]
            if not previous.lstrip().startswith(("-", "*", "+", ">", "|")):
                add(previous.strip())
    ids = {name for line in lines for name in ID_ATTR.findall(blank_inline(line))}
    return found | ids


def link_targets(text: str) -> list[tuple[int, str]]:
    """Inline links match over the whole text, so a label that wraps lines is read; a blank line ends a label."""
    found: list[tuple[int, str]] = []
    joined = strip_comments("\n".join(strip_code(text.split("\n"))))
    lines = joined.split("\n")
    number, counted = 1, 0
    for match in INLINE_LINK.finditer(joined):
        number += joined.count("\n", counted, match.start())
        counted = match.start()
        if "\n\n" not in match.group(0):
            found.append((number, match.group(1)))
    for number, line in enumerate(lines, start=1):
        if "]:" in line and (ref := REF_DEF.match(line)):
            found.append((number, ref.group(1)))
        if "href" in line or "src" in line:
            found.extend((number, attr) for attr in HTML_ATTR.findall(line))
    return found


def normalize(path: str) -> str:
    return "docs/" + path[len("literature/") :] if path.startswith("literature/") else path


def is_relocated_link(source: str, resolved: str, tracked: set[str]) -> bool:
    """A link from a replay bundle's README to a proofs/NAME.v that the repository no longer tracks."""
    if RELOCATED_TARGET.fullmatch(resolved) is None or resolved in tracked:
        return False
    bundle = PurePosixPath(source)
    return (
        bundle.name == "README.md"
        and bundle.parent.parent.as_posix() == "docs/evidence"
        and bundle.parent.joinpath("replay_rocq.sh").as_posix() in tracked
    )


def pins(value: object, source: str, digest: str) -> bool:
    """Whether a plan holds an evidence entry that names the document and its digest."""
    if isinstance(value, dict):
        if value.get("ref") == source and value.get("sha256") == digest:
            return True
        return any(pins(member, source, digest) for member in value.values())
    return isinstance(value, list) and any(pins(member, source, digest) for member in value)


def is_pinned_plan_link(root: Path, source: str, resolved: str, tracked: set[str]) -> bool:
    """A link to a plan in the other plan folder, from a document whose digest a plan holds."""
    match = PLAN.fullmatch(resolved)
    if match is None or f"docs/state/plans/{'' if match[1] else 'open/'}{match[2]}" not in tracked:
        return False
    digest = hashlib.sha256((root / source).read_bytes()).hexdigest()
    plans = [root / path for path in tracked if PLAN.fullmatch(path)]
    return any(pins(json.loads(plan.read_text(encoding="utf-8")), source, digest) for plan in plans if plan.is_file())


def resolve(source: str, path: str) -> str | None:
    """The repository path that a link of source names, None for one that leaves the repository."""
    parts = [] if path.startswith("/") else source.split("/")[:-1]
    for part in path.split("/"):
        if part == "..":
            if not parts:
                return None
            parts.pop()
        elif part not in ("", "."):
            parts.append(part)
    return normalize("/".join(parts))


def parent_directories(paths: set[str]) -> set[str]:
    found: set[str] = set()
    for path in paths:
        while (path := path.rpartition("/")[0]) and path not in found:
            found.add(path)
    return found


def check(root: Path, tracked: set[str], files: list[str]) -> list[str]:
    """Return one `path:line: message` per broken link or anchor."""
    tracked_n = {normalize(p) for p in tracked}
    directories = parent_directories(tracked_n)
    anchor_cache: dict[str, set[str]] = {}

    def anchors(path: str) -> set[str]:
        if path not in anchor_cache:
            real = root / path
            if not real.is_file() and path.startswith("docs/"):
                real = root / "literature" / path[len("docs/") :]
            anchor_cache[path] = anchors_of(real.read_text(encoding="utf-8", errors="replace"))
        return anchor_cache[path]

    problems: list[str] = []
    for source in files:
        text = (root / source).read_text(encoding="utf-8", errors="replace")
        for number, raw in link_targets(text):
            target = raw[1:-1] if raw.startswith("<") and raw.endswith(">") else raw
            if not target or SCHEME.match(target) or target.startswith("//"):
                continue
            path_part, _, fragment = target.partition("#")
            path_part = unquote(path_part.split("?", 1)[0])
            fragment = unquote(fragment)
            resolved = resolve(source, path_part) if path_part else normalize(source)
            if resolved is None:
                problems.append(f"{source}:{number}: link leaves the repository: {target}")
                continue
            if is_relocated_link(source, resolved, tracked_n):
                continue
            if resolved not in tracked_n and is_pinned_plan_link(root, source, resolved, tracked_n):
                continue
            if resolved and resolved not in tracked_n and resolved.rstrip("/") not in directories:
                problems.append(f"{source}:{number}: broken link target: {target}")
                continue
            if fragment and resolved in tracked_n and resolved.endswith(".md"):
                if fragment not in anchors(resolved):
                    problems.append(f"{source}:{number}: broken anchor: {target}")
    return problems


def tracked_files(root: Path) -> set[str]:
    output = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"], check=True, capture_output=True, text=True
    ).stdout
    return {p for p in output.split("\0") if p}


def run(root: Path) -> int:
    tracked = tracked_files(root)
    files = sorted(p for p in tracked if p.endswith(".md") and not is_excluded(p) and (root / p).is_file())
    problems = check(root, tracked, files)
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} broken link(s) in {len(files)} Markdown files", file=sys.stderr)
        return 1
    print(f"checked {len(files)} Markdown files: every relative link and anchor resolves")
    return 0


def self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="md-links-") as name:
        root = Path(name)
        (root / "docs/notes").mkdir(parents=True)
        (root / "docs/notes/target.md").write_text(
            "# Title\n\n## Repeated\n\n## Repeated\n\n## A `code` Heading: 1.5 (x_y)\n\n"
            "## Tagged [E][I]\n\n## Linked [word][def]\n\n[def]: target.md\n\nSetext\n------\n"
            '<a id="named"></a>\n\n```\n# not a heading\n```\n<!--\n# Ghost\n-->\n',
            encoding="utf-8",
        )
        good = (
            "[a](notes/target.md) [b](notes/target.md#title) [c](notes/target.md#repeated-1)\n"
            "[d](notes/target.md#a-code-heading-15-x_y) [e](notes/target.md#setext) [f](notes/target.md#named)\n"
            "[g](https://example.invalid/x#y) [h](#local) [i](../literature/notes/target.md)\n"
            "[j](notes/) `[inline](missing.md)`\n\n```\n[fenced](missing.md)\n```\n\n## Local\n"
            "[k](notes/target.md#tagged-ei) [l](notes/target.md#linked-word)\n"
            "[ref]: notes/target.md#title\n"
            "Text.[^1]\n\n[^1]: Supporting details\n<!-- [old](missing.md) -->\n"
        )
        (root / "docs/good.md").write_text(good, encoding="utf-8")
        (root / "literature").symlink_to("docs")
        bad = (
            "[x](notes/missing.md)\n[y](notes/target.md#no-such-heading)\n[z](#nothing-here)\n[w](../../outside.md)\n"
            "A [label that\nwraps](notes/wrapped-missing.md) across lines.\n"
            "[case](notes/target.md#Title) [ghost](notes/target.md#ghost) [tag](notes/target.md#tagged-e)\n"
        )
        (root / "docs/bad.md").write_text(bad, encoding="utf-8")
        tracked = {"docs/notes/target.md", "docs/good.md", "docs/bad.md"}
        bundle = root / "docs/evidence/bundle"
        bundle.mkdir(parents=True)
        for name in ("README.md", "notes.md"):
            (bundle / name).write_text("[moved](../../../proofs/Moved.v)\n", encoding="utf-8")
        (root / "docs/other.md").write_text("[moved](../proofs/Moved.v)\n", encoding="utf-8")
        tracked |= {"docs/evidence/bundle/README.md", "docs/evidence/bundle/notes.md", "docs/other.md"}
        tracked.add("docs/evidence/bundle/replay_rocq.sh")
        accepted = check(root, tracked, ["docs/evidence/bundle/README.md"])
        rejected = check(root, tracked, ["docs/evidence/bundle/notes.md", "docs/other.md"])
        if accepted or len(rejected) != 2:
            print("self-test: a relocated link is accepted only from the README of a replay bundle")
            return 1
        links = "[a](state/plans/one.json) [b](state/plans/open/two.json)\n[c](state/plans/gone.json)\n"
        # copy.md has the bytes of pinned.md, and a plan states the digest of free.md outside an evidence entry.
        for name, tail in (("pinned.md", "pinned"), ("copy.md", "pinned"), ("free.md", "free")):
            (root / "docs" / name).write_text(f"{links}{tail}\n", encoding="utf-8")
        plans = {"docs/state/plans/open/one.json", "docs/state/plans/two.json"}
        (root / "docs/state/plans/open").mkdir(parents=True)
        documents = ["docs/pinned.md", "docs/copy.md", "docs/free.md"]
        digests = [hashlib.sha256((root / name).read_bytes()).hexdigest() for name in documents]
        record = {"receipts": [{"evidence": [{"ref": documents[0], "sha256": digests[0]}]}], "note": digests[2]}
        for name in plans:
            (root / name).write_text(json.dumps(record), encoding="utf-8")
        deleted = "docs/state/plans/open/deleted.json"
        broken = [line.split(":")[0] for line in check(root, plans | {deleted, *documents}, documents)]
        if broken != ["docs/pinned.md", *["docs/copy.md"] * 3, *["docs/free.md"] * 3]:
            print("self-test: a link to the other plan folder is accepted only from a document that a plan pins")
            return 1
        if problems := check(root, tracked, ["docs/good.md"]):
            print("self-test: false positives:\n" + "\n".join(problems))
            return 1
        found = check(root, tracked, ["docs/bad.md"])
        wanted = (
            "notes/missing.md",
            "no-such-heading",
            "nothing-here",
            "outside.md",
            "wrapped-missing.md",
            "#Title",
            "#ghost",
            "#tagged-e",
        )
        if len(found) != len(wanted) or any(not any(w in line for line in found) for w in wanted):
            print("self-test: planted defects not all reported:\n" + "\n".join(found))
            return 1
    print("self-test passed: 8 planted defects reported, 0 false positives, relocated links bound to bundle READMEs")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    return self_test() if arguments.self_test else run(arguments.root)


if __name__ == "__main__":
    sys.exit(main())
