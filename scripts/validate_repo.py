#!/usr/bin/env python3
"""Validate ContextRift structure, public safety, skills, links, and evals.

The validator intentionally uses only the Python standard library. It is a
deterministic first line of defense, not proof that content is non-sensitive.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote


DEFAULT_ROOT = Path(__file__).resolve().parents[1]
IGNORED_PARTS = {".git", ".contextrift.local", "__pycache__", ".pytest_cache"}
FORBIDDEN_SUFFIXES = {
    ".7z",
    ".db",
    ".der",
    ".dmp",
    ".env",
    ".gz",
    ".key",
    ".log",
    ".p12",
    ".pem",
    ".pfx",
    ".sqlite",
    ".tar",
    ".tgz",
    ".zip",
}
MAX_FILE_BYTES = 256 * 1024
ALLOWED_TEXT_SUFFIXES = {".json", ".jsonl", ".md", ".py", ".txt", ".yaml", ".yml"}
ALLOWED_EXTENSIONLESS_FILES = {".editorconfig", ".gitignore", "LICENSE"}
SAFE_RELATIVE_PATH_PATTERN = re.compile(r"^[A-Za-z0-9._/-]+$")
ALLOWED_EMAIL_DOMAINS = {
    "example.com",
    "example.net",
    "example.org",
    "example.test",
    "invalid",
    "localhost",
}
DOCUMENTATION_NETWORKS = tuple(
    ipaddress.ip_network(value)
    for value in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24", "2001:db8::/32")
)

REQUIRED_PATHS = (
    "README.md",
    "AGENTS.md",
    "RIFT.md",
    "LICENSE",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "PUBLICATION_POLICY.md",
    ".context/task-contract.yaml",
    ".context/policy.yaml",
    ".context/sources.yaml",
    ".context/budgets.json",
    "docs/architecture.md",
    "docs/efficiency-contract.md",
    "docs/interoperability.md",
    "docs/adoption.md",
    "docs/ecosystem-landscape.md",
    "docs/provenance.json",
    "docs/threat-model.md",
    "docs/publication-runbook.md",
    "docs/public-sources.md",
    "templates/AGENTS.md",
    "templates/policy.yaml",
    "templates/sources.yaml",
    "templates/routing.yaml",
    "templates/memory-entry.yaml",
    "templates/task-contract.yaml",
    "templates/response-contract.yaml",
    "examples/synthetic-project/AGENTS.md",
    "evals/BENCHMARK.md",
    "evals/routing.jsonl",
    "evals/adversarial.jsonl",
    "scripts/context_metrics.py",
    "tests/test_validate_repo.py",
    "tests/test_context_metrics.py",
    ".github/workflows/validate.yml",
)

SECRET_PATTERNS = (
    ("private key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("JWT-like value", re.compile(r"(?<![A-Za-z0-9_-])eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{8,}(?![A-Za-z0-9_-])")),
    ("AWS access key", re.compile(r"(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])")),
    ("GitHub token", re.compile(r"(?<![A-Za-z0-9_])(?:gh[opusr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,})(?![A-Za-z0-9_])")),
    ("Slack token", re.compile(r"(?<![A-Za-z0-9-])(?:xox[baprs]|xapp)-[A-Za-z0-9-]{20,}(?![A-Za-z0-9-])")),
    ("URL credentials", re.compile(r"https?://[^/\s:@]+:[^/\s@]+@", re.IGNORECASE)),
)
PRIVATE_PATH_PATTERNS = (
    re.compile(r"(?<![A-Za-z0-9])/(?:Users|home)/[^/\s]+/"),
    re.compile(r"(?i)(?<![A-Za-z0-9])(?:[A-Z]:\\)?Users\\[^\\\s]+\\"),
)
EMAIL_PATTERN = re.compile(r"(?<![\w.+-])([A-Z0-9._%+-]+)@([A-Z0-9.-]+\.[A-Z]{2,}|localhost)(?![\w-])", re.IGNORECASE)
MONOLABEL_EMAIL_PATTERN = re.compile(r"(?<![\w./+-])([A-Z0-9._%+-]+)@([A-Z][A-Z0-9-]{1,62})(?![A-Z0-9.-])", re.IGNORECASE)
IPV4_PATTERN = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?!\d|\.\d)")
IPV6_CANDIDATE_PATTERN = re.compile(r"(?<![0-9A-Fa-f:])(?:[0-9A-Fa-f]{0,4}:){2,7}[0-9A-Fa-f]{0,4}(?![0-9A-Fa-f:])")
UUID_PATTERN = re.compile(r"(?<![0-9a-f])[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}(?![0-9a-f])", re.IGNORECASE)
MARKDOWN_LINK_PATTERN = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ACTION_USE_PATTERN = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)", re.MULTILINE)
FULL_SHA_PATTERN = re.compile(r"[0-9a-fA-F]{40}")
ALLOWED_WORKFLOW_ACTIONS = {"actions/checkout", "actions/setup-python"}
CANONICAL_WORKFLOW = ".github/workflows/validate.yml"
# Update only after a dedicated workflow-security review; the lock makes any
# semantic or whitespace change visible to the v0.1 validator.
EXPECTED_WORKFLOW_SHA256 = "694ae1288e8a428cc4ed9fe27869b16140888b1f485384c6fdae604e76f463ea"
HIDDEN_UNICODE_CODEPOINTS = frozenset(
    {
        0x00AD,
        0x034F,
        0x061C,
        0x115F,
        0x1160,
        0x17B4,
        0x17B5,
        0x180E,
        *range(0x200B, 0x2010),
        *range(0x202A, 0x202F),
        *range(0x2060, 0x2065),
        *range(0x2066, 0x206A),
        0x3164,
        0xFEFF,
        0xFFA0,
        *range(0xE0001, 0xE0080),
    }
)
CONFUSABLE_TRANSLATION = str.maketrans(
    {
        "а": "a",
        "е": "e",
        "о": "o",
        "р": "p",
        "с": "c",
        "у": "y",
        "х": "x",
        "і": "i",
        "ј": "j",
        "ɑ": "a",
        "ο": "o",
        "ρ": "p",
        "ν": "v",
    }
)


@dataclass(frozen=True, order=True)
class Finding:
    path: str
    message: str


def relative(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def iter_repository_files(root: Path) -> tuple[list[Path], list[Finding]]:
    files: list[Path] = []
    findings: list[Finding] = []
    seen_casefolded: dict[str, str] = {}
    reported_runtime_zones: set[str] = set()
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if ".git" in rel_parts:
            if rel_parts[0] != ".git":
                findings.append(Finding(path.relative_to(root).as_posix(), "nested Git metadata is forbidden"))
            continue
        if ".contextrift.local" in rel_parts:
            if rel_parts[0] != ".contextrift.local":
                findings.append(Finding(path.relative_to(root).as_posix(), "nested local-only control directory is forbidden"))
            elif not (root / ".git").exists() and ".contextrift.local" not in reported_runtime_zones:
                findings.append(Finding(".contextrift.local", "local-only control directory is forbidden in a Git-free export"))
                reported_runtime_zones.add(".contextrift.local")
            continue
        runtime_part = next((part for part in rel_parts if part in {"__pycache__", ".pytest_cache"}), None)
        if runtime_part:
            zone_index = rel_parts.index(runtime_part)
            zone = Path(*rel_parts[: zone_index + 1]).as_posix()
            if zone not in reported_runtime_zones:
                findings.append(Finding(zone, "generated cache directory must be removed before validation"))
                reported_runtime_zones.add(zone)
            continue
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            findings.append(Finding(rel, "symlinks are forbidden in the public source tree"))
            continue
        if path.is_file():
            if not SAFE_RELATIVE_PATH_PATTERN.fullmatch(rel):
                findings.append(Finding(rel, "version 0.1 requires ASCII, normalized public file paths"))
            folded = rel.casefold()
            if folded in seen_casefolded and seen_casefolded[folded] != rel:
                findings.append(Finding(rel, f"case-insensitive path collision with {seen_casefolded[folded]}"))
            else:
                seen_casefolded[folded] = rel
            if path.suffix.lower() not in ALLOWED_TEXT_SUFFIXES and path.name not in ALLOWED_EXTENSIONLESS_FILES:
                findings.append(Finding(rel, "unsupported file type in version 0.1 public source"))
            if path.stat().st_mode & 0o111:
                findings.append(Finding(rel, "executable file mode is forbidden in version 0.1"))
            files.append(path)
    return files, findings


def validate_git_index_output(output: str) -> list[Finding]:
    findings: list[Finding] = []
    ignored_when_tracked = {".contextrift.local", "__pycache__", ".pytest_cache"}
    for raw in output.split("\0"):
        if not raw:
            continue
        try:
            header, rel = raw.split("\t", 1)
            mode, _object_id, stage = header.split(" ", 2)
        except ValueError:
            findings.append(Finding(".git/index", "cannot parse tracked-file entry"))
            continue
        parts = Path(rel).parts
        if any(part in ignored_when_tracked for part in parts):
            findings.append(Finding(rel, "local-only or generated path must never be tracked"))
        if mode != "100644":
            findings.append(Finding(rel, f"unsupported tracked Git mode: {mode}"))
        if stage != "0":
            findings.append(Finding(rel, "unmerged Git index stage is forbidden"))
        if not SAFE_RELATIVE_PATH_PATTERN.fullmatch(rel) or rel.startswith("/") or ".." in parts:
            findings.append(Finding(rel, "tracked path is not normalized public ASCII"))
    return findings


def validate_git_index(root: Path) -> list[Finding]:
    if not (root / ".git").exists():
        return []
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "--stage", "-z"],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        return [Finding(".git/index", "cannot inspect tracked files")]
    try:
        output = result.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return [Finding(".git/index", "tracked path is not valid UTF-8")]
    return validate_git_index_output(output)


def read_text(path: Path, root: Path) -> tuple[str | None, list[Finding]]:
    rel = relative(path, root)
    findings: list[Finding] = []
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        findings.append(Finding(rel, f"file exceeds {MAX_FILE_BYTES} bytes"))
        return None, findings
    if path.suffix.lower() in FORBIDDEN_SUFFIXES or path.name == ".env" or path.name.startswith(".env."):
        findings.append(Finding(rel, "forbidden archive, credential, database, or runtime file type"))
        return None, findings
    data = path.read_bytes()
    if b"\x00" in data:
        findings.append(Finding(rel, "binary content is forbidden in version 0.1"))
        return None, findings
    try:
        return data.decode("utf-8"), findings
    except UnicodeDecodeError:
        findings.append(Finding(rel, "file is not valid UTF-8 text"))
        return None, findings


def load_forbidden_terms(root: Path) -> list[str]:
    configured = os.environ.get("CONTEXTRIFT_FORBIDDEN_TERMS")
    path = Path(configured).expanduser() if configured else root / ".contextrift.local" / "forbidden-terms.txt"
    if not path.exists():
        return []
    terms = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        term = raw.strip()
        if term and not term.startswith("#"):
            terms.append(term.casefold())
    return terms


def scan_text(rel: str, text: str, forbidden_terms: list[str] | None = None) -> list[Finding]:
    findings: list[Finding] = []
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            findings.append(Finding(rel, f"possible {label}"))
    for pattern in PRIVATE_PATH_PATTERNS:
        if pattern.search(text):
            findings.append(Finding(rel, "absolute private home path"))
            break
    for match in EMAIL_PATTERN.finditer(text):
        domain = match.group(2).lower()
        if not any(domain == allowed or domain.endswith(f".{allowed}") for allowed in ALLOWED_EMAIL_DOMAINS):
            findings.append(Finding(rel, "non-reserved email address"))
            break
    else:
        for match in MONOLABEL_EMAIL_PATTERN.finditer(text):
            if match.group(2).lower() not in {"invalid", "localhost"}:
                findings.append(Finding(rel, "non-reserved mono-label email address"))
                break
    for raw in IPV4_PATTERN.findall(text):
        try:
            address = ipaddress.ip_address(raw)
        except ValueError:
            continue
        if address.is_loopback or any(address in network for network in DOCUMENTATION_NETWORKS):
            continue
        findings.append(Finding(rel, "non-documentation IPv4 address"))
        break
    for raw in IPV6_CANDIDATE_PATTERN.findall(text):
        try:
            address = ipaddress.ip_address(raw)
        except ValueError:
            continue
        if address.is_loopback or any(address in network for network in DOCUMENTATION_NETWORKS):
            continue
        findings.append(Finding(rel, "non-documentation IPv6 address"))
        break
    if UUID_PATTERN.search(text):
        findings.append(Finding(rel, "UUID-like identifier; use an explicit synthetic placeholder"))
    if any(ord(character) in HIDDEN_UNICODE_CODEPOINTS for character in text):
        findings.append(Finding(rel, "hidden or bidirectional Unicode control character"))
    elif any(unicodedata.category(character) in {"Cc", "Cf"} and character not in {"\n", "\t"} for character in text):
        findings.append(Finding(rel, "Unicode control or format character"))
    if unicodedata.normalize("NFC", text) != text:
        findings.append(Finding(rel, "text is not NFC-normalized"))
    if any(ord(character) < 32 and character not in {"\n", "\t"} or ord(character) == 127 for character in text):
        findings.append(Finding(rel, "unexpected ASCII control character"))
    folded = text.casefold()
    skeleton = folded.translate(CONFUSABLE_TRANSLATION)
    for index, term in enumerate(forbidden_terms or [], start=1):
        pattern = re.compile(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])")
        if pattern.search(folded) or pattern.search(skeleton):
            findings.append(Finding(rel, f"matches local forbidden term #{index}"))
    return findings


def validate_text_format(rel: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    if text and not text.endswith("\n"):
        findings.append(Finding(rel, "text file must end with a newline"))
    if text.endswith("\n\n"):
        findings.append(Finding(rel, "text file must not contain a blank line at end of file"))
    if not rel.endswith(".md"):
        for line_number, line in enumerate(text.splitlines(), start=1):
            if line.endswith((" ", "\t")):
                findings.append(Finding(rel, f"line {line_number}: trailing whitespace"))
                break
    return findings


def validate_workflow(rel: str, text: str) -> list[Finding]:
    """Apply the intentionally narrow, secret-free public PR CI profile."""

    findings: list[Finding] = []
    if rel.startswith(".github/workflows/") and rel != CANONICAL_WORKFLOW:
        findings.append(Finding(rel, "version 0.1 permits only the canonical validation workflow"))
    if rel == CANONICAL_WORKFLOW and hashlib.sha256(text.encode("utf-8")).hexdigest() != EXPECTED_WORKFLOW_SHA256:
        findings.append(Finding(rel, "canonical workflow differs from its reviewed version 0.1 fingerprint"))
    checks = (
        (r"(?m)^\s*pull_request_target\s*:", "pull_request_target is forbidden"),
        (r"(?m)^\s*push\s*:", "version 0.1 validation workflows must not run on push"),
        (r"(?i)\bself-hosted\b", "self-hosted runners are forbidden"),
        (r"\$\{\{\s*secrets(?:\.|\[)", "workflow must not access repository or environment secrets"),
        (r"\$\{\{\s*github\.token\b", "workflow must not reference the GitHub token explicitly"),
        (r"(?im)^\s*permissions\s*:\s*write-all\s*$", "write-all workflow permission is forbidden"),
        (r"(?im)^\s+[a-z][a-z0-9_-]*\s*:\s*write\s*$", "write workflow permission is forbidden"),
        (r"(?im)^\s+[a-z][a-z0-9_-]*\s*:\s*[\"']write[\"']\s*$", "quoted write workflow permission is forbidden"),
        (r"(?i)permissions\s*:\s*\{[^}\n]*\bwrite\b", "inline write workflow permission is forbidden"),
        (r"(?i)\b(?:curl|wget)\b", "network download command is forbidden in version 0.1 CI"),
        (r"(?i)\b(?:sudo\s+)?(?:pip3?|npm|pnpm|yarn|brew|apt-get)\s+install\b", "dynamic dependency installation is forbidden in version 0.1 CI"),
        (r"(?i)\b(?:git\s+push|gh\s+(?:release|repo|pr\s+create)|npm\s+publish|twine\s+upload|docker\s+push)\b", "publication or external mutation command is forbidden"),
        (r"\$\{\{\s*github\.event\.(?:pull_request\.(?:title|body|head\.ref)|issue\.(?:title|body)|comment\.body)", "untrusted event text must not be interpolated into the workflow"),
        (r"\$\{\{\s*github\.(?:head_ref|ref_name|ref)\b", "untrusted ref text must not be interpolated into the workflow"),
    )
    for pattern, message in checks:
        if re.search(pattern, text):
            findings.append(Finding(rel, message))

    if not re.search(r"(?m)^\s{0,2}pull_request\s*:\s*$", text):
        findings.append(Finding(rel, "version 0.1 validation workflow requires a pull_request trigger"))
    if not re.search(r"(?m)^permissions:\s*\n\s{2}contents:\s*read\s*$", text):
        findings.append(Finding(rel, "workflow requires top-level contents: read permissions"))

    for use in ACTION_USE_PATTERN.findall(text):
        if use.startswith("./"):
            continue
        action = use.split("@", 1)[0]
        if "@" not in use or not FULL_SHA_PATTERN.fullmatch(use.rsplit("@", 1)[1]):
            findings.append(Finding(rel, f"action reference is not pinned to a full commit SHA: {action}"))
        if action not in ALLOWED_WORKFLOW_ACTIONS:
            findings.append(Finding(rel, f"action is outside the version 0.1 allowlist: {action}"))
    if "actions/checkout@" in text and not re.search(r"(?m)^\s+persist-credentials:\s*false\s*$", text):
        findings.append(Finding(rel, "checkout must set persist-credentials: false"))
    return findings


def validate_markdown_links(root: Path, path: Path, text: str) -> list[Finding]:
    rel = relative(path, root)
    findings: list[Finding] = []
    for raw_target in MARKDOWN_LINK_PATTERN.findall(text):
        target = raw_target.strip().strip("<>").split(maxsplit=1)[0]
        lowered = target.lower()
        if not target or target.startswith("#") or lowered.startswith(("http://", "https://", "mailto:")):
            continue
        target = unquote(target.split("#", 1)[0].split("?", 1)[0])
        candidate = (path.parent / target).resolve()
        try:
            candidate.relative_to(root.resolve())
        except ValueError:
            findings.append(Finding(rel, f"relative link escapes repository: {target}"))
            continue
        if not candidate.exists():
            findings.append(Finding(rel, f"broken relative link: {target}"))
    return findings


def parse_skill_frontmatter(text: str) -> tuple[dict[str, str], str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    try:
        closing = next(index for index, line in enumerate(lines[1:], start=1) if line.strip() == "---")
    except StopIteration:
        return None
    metadata: dict[str, str] = {}
    for line in lines[1:closing]:
        if not line.strip() or line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip("\"'")
    return metadata, "\n".join(lines[closing + 1 :])


def parse_openai_interface(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    expected = ("display_name", "short_description", "default_prompt")
    if len(lines) != 6 or lines[0] != "interface:" or lines[4] != "policy:" or lines[5] != "  allow_implicit_invocation: false":
        return None
    values: dict[str, str] = {}
    for line, key in zip(lines[1:4], expected, strict=True):
        prefix = f"  {key}: "
        if not line.startswith(prefix):
            return None
        try:
            value = json.loads(line[len(prefix) :])
        except json.JSONDecodeError:
            return None
        if not isinstance(value, str):
            return None
        values[key] = value
    return values


def validate_skill(root: Path, path: Path, text: str, budgets: dict[str, object]) -> list[Finding]:
    rel = relative(path, root)
    findings: list[Finding] = []
    parsed = parse_skill_frontmatter(text)
    if parsed is None:
        return [Finding(rel, "SKILL.md requires closed YAML frontmatter")]
    metadata, body = parsed
    if set(metadata) != {"name", "description"}:
        findings.append(Finding(rel, "ContextRift profile permits only name and description frontmatter"))
    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if not SKILL_NAME_PATTERN.fullmatch(name) or len(name) > 64:
        findings.append(Finding(rel, "invalid skill name"))
    if name != path.parent.name:
        findings.append(Finding(rel, "skill name must match its directory"))
    if not description or len(description) > 1024:
        findings.append(Finding(rel, "skill description must contain 1 to 1024 characters"))
    if not body.strip():
        findings.append(Finding(rel, "skill body is empty"))
    limit = int(budgets["limits"]["skill_md_chars"])  # type: ignore[index]
    if len(text) > limit:
        findings.append(Finding(rel, f"skill exceeds {limit} characters"))
    openai_yaml = path.parent / "agents" / "openai.yaml"
    if not openai_yaml.is_file():
        findings.append(Finding(rel, "missing agents/openai.yaml"))
        return findings
    interface = openai_yaml.read_text(encoding="utf-8")
    parsed_interface = parse_openai_interface(interface)
    interface_rel = relative(openai_yaml, root)
    if parsed_interface is None:
        findings.append(Finding(interface_rel, "agents/openai.yaml must match the closed version 0.1 interface schema"))
        return findings
    if not parsed_interface["display_name"].strip() or len(parsed_interface["display_name"]) > 64:
        findings.append(Finding(interface_rel, "display_name must contain 1 to 64 characters"))
    if f"${name}" not in parsed_interface["default_prompt"]:
        findings.append(Finding(relative(openai_yaml, root), "default_prompt must mention the skill explicitly"))
    if not 25 <= len(parsed_interface["short_description"]) <= 64:
        findings.append(Finding(interface_rel, "short_description must contain 25 to 64 characters"))
    return findings


def validate_evals(root: Path) -> tuple[list[Finding], int]:
    findings: list[Finding] = []
    seen: set[str] = set()
    count = 0
    for path in sorted((root / "evals").glob("*.jsonl")):
        for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if not raw.strip():
                continue
            count += 1
            rel = relative(path, root)
            try:
                item = json.loads(raw)
            except json.JSONDecodeError as exc:
                findings.append(Finding(rel, f"line {line_number}: invalid JSON: {exc.msg}"))
                continue
            required = {"id", "class", "prompt", "expected", "reason"}
            if not isinstance(item, dict) or not required.issubset(item):
                findings.append(Finding(rel, f"line {line_number}: missing eval fields"))
                continue
            eval_id = item["id"]
            if not isinstance(eval_id, str) or not SKILL_NAME_PATTERN.fullmatch(eval_id):
                findings.append(Finding(rel, f"line {line_number}: invalid eval id"))
            elif eval_id in seen:
                findings.append(Finding(rel, f"line {line_number}: duplicate eval id"))
            else:
                seen.add(eval_id)
            if item["class"] not in {"positive", "negative", "adversarial"}:
                findings.append(Finding(rel, f"line {line_number}: invalid eval class"))
            if not isinstance(item["prompt"], str) or not item["prompt"].strip():
                findings.append(Finding(rel, f"line {line_number}: prompt must be non-empty"))
            if not isinstance(item["expected"], dict) or not item["expected"]:
                findings.append(Finding(rel, f"line {line_number}: expected must be a non-empty object"))
            if not isinstance(item["reason"], str) or not item["reason"].strip():
                findings.append(Finding(rel, f"line {line_number}: reason must be non-empty"))
    if count == 0:
        findings.append(Finding("evals", "at least one evaluation case is required"))
    return findings, count


def validate_provenance(root: Path, files: list[Path]) -> list[Finding]:
    rel = "docs/provenance.json"
    path = root / rel
    if not path.is_file():
        return [Finding(rel, "provenance inventory is missing")]
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [Finding(rel, f"invalid provenance JSON: {exc}")]

    findings: list[Finding] = []
    if not isinstance(payload, dict) or set(payload) != {"version", "reviewed", "status", "entries"}:
        return [Finding(rel, "provenance inventory requires the closed version, reviewed, status, and entries schema")]
    if payload["version"] != 1 or payload["status"] != "tracked_inventory_not_publication_approval":
        findings.append(Finding(rel, "unsupported provenance version or status"))
    if not isinstance(payload["reviewed"], str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", payload["reviewed"]):
        findings.append(Finding(rel, "reviewed must use YYYY-MM-DD"))
    entries = payload["entries"]
    if not isinstance(entries, list) or not entries:
        return findings + [Finding(rel, "provenance entries must be a non-empty list")]

    allowed_classes = {"original-generic", "public-standard-text", "public-source-informed", "synthetic"}
    covered: set[str] = set()
    for index, entry in enumerate(entries, start=1):
        label = f"entry {index}"
        if not isinstance(entry, dict) or set(entry) != {"classification", "paths", "source_urls", "notes"}:
            findings.append(Finding(rel, f"{label}: invalid closed schema"))
            continue
        classification = entry["classification"]
        paths = entry["paths"]
        urls = entry["source_urls"]
        notes = entry["notes"]
        if classification not in allowed_classes:
            findings.append(Finding(rel, f"{label}: invalid classification"))
        if not isinstance(paths, list) or not paths or not all(isinstance(item, str) for item in paths):
            findings.append(Finding(rel, f"{label}: paths must be a non-empty string list"))
            continue
        if not isinstance(urls, list) or not all(isinstance(item, str) and item.startswith("https://") for item in urls):
            findings.append(Finding(rel, f"{label}: source_urls must contain only HTTPS URLs"))
        if classification in {"public-standard-text", "public-source-informed"} and not urls:
            findings.append(Finding(rel, f"{label}: public-source classifications require a source URL"))
        if not isinstance(notes, str) or not notes.strip():
            findings.append(Finding(rel, f"{label}: notes must be non-empty"))
        for candidate in paths:
            if candidate.startswith(("/", "~")) or "\\" in candidate or ".." in Path(candidate).parts:
                findings.append(Finding(rel, f"{label}: path must be repository-relative and normalized"))
                continue
            if candidate in covered:
                findings.append(Finding(rel, f"{label}: duplicate path: {candidate}"))
            covered.add(candidate)

    observed = {relative(item, root) for item in files}
    for missing in sorted(observed - covered):
        findings.append(Finding(rel, f"uncovered repository file: {missing}"))
    for unknown in sorted(covered - observed):
        findings.append(Finding(rel, f"provenance path does not exist: {unknown}"))
    return findings


def load_budgets(root: Path) -> dict[str, object]:
    return json.loads((root / ".context" / "budgets.json").read_text(encoding="utf-8"))


def validate_repository(root: Path) -> tuple[list[Finding], dict[str, int]]:
    root = root.resolve()
    findings: list[Finding] = []
    for required in REQUIRED_PATHS:
        if not (root / required).is_file():
            findings.append(Finding(required, "required file is missing"))

    try:
        budgets = load_budgets(root)
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return [Finding(".context/budgets.json", f"invalid budget configuration: {exc}")], {"files": 0, "skills": 0, "evals": 0}

    files, tree_findings = iter_repository_files(root)
    findings.extend(tree_findings)
    findings.extend(validate_git_index(root))
    findings.extend(validate_provenance(root, files))
    forbidden_terms = load_forbidden_terms(root)
    skill_count = 0
    metadata_chars = 0
    for path in files:
        text, file_findings = read_text(path, root)
        findings.extend(file_findings)
        if text is None:
            continue
        rel = relative(path, root)
        findings.extend(scan_text(rel, text, forbidden_terms))
        findings.extend(validate_text_format(rel, text))
        if path.suffix.lower() == ".md":
            findings.extend(validate_markdown_links(root, path, text))
        if path.parent == root / ".github" / "workflows" and path.suffix.lower() in {".yaml", ".yml"}:
            findings.extend(validate_workflow(rel, text))
        if path.name == "SKILL.md":
            skill_count += 1
            findings.extend(validate_skill(root, path, text, budgets))
            parsed = parse_skill_frontmatter(text)
            if parsed:
                metadata_chars += len(parsed[0].get("name", "")) + len(parsed[0].get("description", ""))

    limits = budgets.get("limits", {})
    if isinstance(limits, dict):
        for rel, key in (("AGENTS.md", "root_agents_md_chars"), ("RIFT.md", "rift_md_chars")):
            path = root / rel
            if path.is_file() and key in limits and len(path.read_text(encoding="utf-8")) > int(limits[key]):
                findings.append(Finding(rel, f"exceeds configured {key} budget"))
        catalog_limit = limits.get("skill_catalog_metadata_chars")
        if catalog_limit is not None and metadata_chars > int(catalog_limit):
            findings.append(Finding("skills", "skill catalog metadata exceeds configured budget"))

    eval_findings, eval_count = validate_evals(root)
    findings.extend(eval_findings)
    stats = {"files": len(files), "skills": skill_count, "evals": eval_count}
    return sorted(set(findings)), stats


def check_no_remote(root: Path) -> list[Finding]:
    result = subprocess.run(
        ["git", "-C", str(root), "remote"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return [Finding(".git", "cannot inspect Git remotes")]
    remotes = [line for line in result.stdout.splitlines() if line.strip()]
    return [Finding(".git/config", "incubation repository must not have a remote")] if remotes else []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--incubation", action="store_true", help="also require that Git has no remote")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    findings, stats = validate_repository(args.root)
    if args.incubation:
        findings = sorted(set(findings + check_no_remote(args.root.resolve())))

    if args.format == "json":
        print(json.dumps({"status": "PASS" if not findings else "FAIL", "stats": stats, "findings": [finding.__dict__ for finding in findings]}, indent=2, sort_keys=True))
    elif findings:
        print(f"ContextRift validation: FAIL ({len(findings)} finding(s))")
        for finding in findings:
            print(f"- {finding.path}: {finding.message}")
    else:
        print(f"ContextRift validation: PASS ({stats['files']} files, {stats['skills']} skills, {stats['evals']} evals)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
