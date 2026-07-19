from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_repo", ROOT / "scripts" / "validate_repo.py")
assert SPEC and SPEC.loader
VALIDATE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VALIDATE
SPEC.loader.exec_module(VALIDATE)


class TextSafetyTests(unittest.TestCase):
    def test_reserved_email_and_documentation_ip_are_allowed(self) -> None:
        findings = VALIDATE.scan_text("sample.md", "security@docs.example.test uses 192.0.2.10")
        self.assertEqual(findings, [])

    def test_private_home_path_is_rejected(self) -> None:
        private_path = "".join(("/", "Users", "/", "private-user", "/project/file.txt"))
        findings = VALIDATE.scan_text("sample.md", f"Read {private_path}")
        self.assertIn("absolute private home path", {item.message for item in findings})

    def test_real_email_is_rejected(self) -> None:
        address = "@".join(("maintainer", "real-domain.dev"))
        findings = VALIDATE.scan_text("sample.md", f"Contact {address}.")
        self.assertIn("non-reserved email address", {item.message for item in findings})

    def test_jwt_like_value_is_rejected(self) -> None:
        value = ".".join(("eyJabcdefghijk", "abcdefghijklmnop", "abcdefghijk"))
        findings = VALIDATE.scan_text("sample.md", value)
        self.assertIn("possible JWT-like value", {item.message for item in findings})

    def test_local_forbidden_term_is_not_echoed(self) -> None:
        findings = VALIDATE.scan_text("sample.md", "InternalFalcon", ["internalfalcon"])
        self.assertEqual(findings[0].message, "matches local forbidden term #1")

    def test_common_confusable_cannot_bypass_forbidden_term(self) -> None:
        disguised = "intern" + chr(0x0430) + "lfalcon"
        findings = VALIDATE.scan_text("sample.md", disguised, ["internalfalcon"])
        self.assertIn("matches local forbidden term #1", {item.message for item in findings})

    def test_bidirectional_unicode_control_is_rejected(self) -> None:
        text = "safe" + chr(0x202E) + "txt"
        findings = VALIDATE.scan_text("sample.md", text)
        self.assertIn("hidden or bidirectional Unicode control character", {item.message for item in findings})

    def test_fine_grained_github_token_is_rejected(self) -> None:
        value = "github" + "_pat_" + ("a" * 24)
        findings = VALIDATE.scan_text("sample.md", value)
        self.assertIn("possible GitHub token", {item.message for item in findings})

    def test_mono_label_email_and_slack_app_token_are_rejected(self) -> None:
        address = "@".join(("maintainer", "corp"))
        token = "xapp-" + ("a" * 24)
        email_findings = VALIDATE.scan_text("sample.md", f"Contact {address}")
        token_findings = VALIDATE.scan_text("sample.md", token)
        self.assertIn("non-reserved mono-label email address", {item.message for item in email_findings})
        self.assertIn("possible Slack token", {item.message for item in token_findings})

    def test_non_nfc_and_additional_invisible_are_rejected(self) -> None:
        decomposed = "Cafe" + chr(0x0301)
        invisible = "safe" + chr(0x034F) + "text"
        self.assertIn("text is not NFC-normalized", {item.message for item in VALIDATE.scan_text("sample.md", decomposed)})
        self.assertIn("hidden or bidirectional Unicode control character", {item.message for item in VALIDATE.scan_text("sample.md", invisible)})

    def test_ipv4_with_sentence_period_and_ipv6_are_rejected(self) -> None:
        ipv4_value = ".".join(("8", "8", "8", "8"))
        ipv6_value = ":".join(("2606", "4700", "4700", "", "1111"))
        ipv4 = VALIDATE.scan_text("sample.md", f"Host {ipv4_value}.")
        ipv6 = VALIDATE.scan_text("sample.md", f"Host {ipv6_value}")
        self.assertIn("non-documentation IPv4 address", {item.message for item in ipv4})
        self.assertIn("non-documentation IPv6 address", {item.message for item in ipv6})

    def test_missing_final_newline_is_rejected(self) -> None:
        findings = VALIDATE.validate_text_format("sample.txt", "text")
        self.assertIn("text file must end with a newline", {item.message for item in findings})

    def test_blank_line_at_end_of_file_is_rejected(self) -> None:
        findings = VALIDATE.validate_text_format("sample.txt", "text\n\n")
        self.assertIn("text file must not contain a blank line at end of file", {item.message for item in findings})


class LinkTests(unittest.TestCase):
    def test_broken_relative_link_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "README.md"
            path.write_text("[missing](docs/missing.md)", encoding="utf-8")
            findings = VALIDATE.validate_markdown_links(root, path, path.read_text(encoding="utf-8"))
            self.assertIn("broken relative link: docs/missing.md", {item.message for item in findings})

    def test_external_link_is_not_resolved_locally(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "README.md"
            text = "[standard](HTTPS://agents.md/)"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(VALIDATE.validate_markdown_links(root, path, text), [])

    def test_broken_inline_image_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "README.md"
            text = "![missing](assets/missing.png)"
            path.write_text(text, encoding="utf-8")
            findings = VALIDATE.validate_markdown_links(root, path, text)
            self.assertIn("broken relative link: assets/missing.png", {item.message for item in findings})


class TreeSafetyTests(unittest.TestCase):
    def test_executable_and_unsupported_file_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = root / "unsafe.sh"
            script.write_text("exit 0\n", encoding="utf-8")
            script.chmod(0o755)
            _, findings = VALIDATE.iter_repository_files(root)
            messages = {item.message for item in findings}
            self.assertIn("unsupported file type in version 0.1 public source", messages)
            self.assertIn("executable file mode is forbidden in version 0.1", messages)

    def test_environment_variant_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / ".env.local"
            path.write_text("SYNTHETIC=true\n", encoding="utf-8")
            text, findings = VALIDATE.read_text(path, root)
            self.assertIsNone(text)
            self.assertIn("forbidden archive, credential, database, or runtime file type", {item.message for item in findings})

    def test_tracked_local_only_path_and_gitlink_are_rejected(self) -> None:
        output = (
            "100644 " + ("1" * 40) + " 0\t.contextrift.local/notes.txt\0"
            + "160000 " + ("2" * 40) + " 0\tvendor/example\0"
        )
        findings = VALIDATE.validate_git_index_output(output)
        messages = {item.message for item in findings}
        self.assertIn("local-only or generated path must never be tracked", messages)
        self.assertIn("unsupported tracked Git mode: 160000", messages)

    def test_generated_cache_is_not_silently_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cache = root / "scripts" / "__pycache__"
            cache.mkdir(parents=True)
            (cache / "generated.pyc").write_bytes(b"synthetic")
            _, findings = VALIDATE.iter_repository_files(root)
            self.assertIn("generated cache directory must be removed before validation", {item.message for item in findings})


class ProvenanceTests(unittest.TestCase):
    def test_uncovered_repository_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "docs").mkdir()
            manifest = root / "docs" / "provenance.json"
            manifest.write_text(
                '{"version":1,"reviewed":"2026-07-19","status":"tracked_inventory_not_publication_approval",'
                '"entries":[{"classification":"original-generic","paths":["docs/provenance.json"],'
                '"source_urls":[],"notes":"synthetic test"}]}\n',
                encoding="utf-8",
            )
            extra = root / "extra.txt"
            extra.write_text("synthetic\n", encoding="utf-8")
            findings = VALIDATE.validate_provenance(root, [manifest, extra])
            self.assertIn("uncovered repository file: extra.txt", {item.message for item in findings})


class EvalTests(unittest.TestCase):
    def test_empty_reason_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "evals").mkdir()
            (root / "evals" / "case.jsonl").write_text(
                '{"id":"synthetic-case","class":"negative","prompt":"Synthetic prompt",'
                '"expected":{"reject":["synthetic"]},"reason":"   "}\n',
                encoding="utf-8",
            )
            findings, count = VALIDATE.validate_evals(root)
            self.assertEqual(count, 1)
            self.assertIn("line 1: reason must be non-empty", {item.message for item in findings})


class RepositoryTests(unittest.TestCase):
    def test_current_repository_passes(self) -> None:
        findings, stats = VALIDATE.validate_repository(ROOT)
        self.assertEqual(findings, [])
        self.assertGreater(stats["files"], 20)
        self.assertGreater(stats["evals"], 0)


class SkillInterfaceTests(unittest.TestCase):
    def test_comment_cannot_fake_disabled_implicit_invocation(self) -> None:
        text = """interface:
  display_name: "Synthetic Skill"
  short_description: "A sufficiently long synthetic description"
  default_prompt: "Use $synthetic-skill."
policy:
  allow_implicit_invocation: true
# allow_implicit_invocation: false
"""
        self.assertIsNone(VALIDATE.parse_openai_interface(text))


class WorkflowTests(unittest.TestCase):
    SAFE = """name: Validate
on:
  pull_request:
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0
        with:
          persist-credentials: false
"""

    def test_minimal_read_only_workflow_is_allowed(self) -> None:
        self.assertEqual(VALIDATE.validate_workflow("fixture.yml", self.SAFE), [])

    def test_mutable_action_reference_is_rejected(self) -> None:
        text = self.SAFE.replace("9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0", "v7")
        findings = VALIDATE.validate_workflow("fixture.yml", text)
        self.assertIn("action reference is not pinned to a full commit SHA: actions/checkout", {item.message for item in findings})

    def test_privileged_trigger_and_secret_are_rejected(self) -> None:
        text = self.SAFE.replace("pull_request:", "pull_request_target:") + "      token: ${{ secrets.RELEASE_TOKEN }}\n"
        messages = {item.message for item in VALIDATE.validate_workflow("fixture.yml", text)}
        self.assertIn("pull_request_target is forbidden", messages)
        self.assertIn("workflow must not access repository or environment secrets", messages)

    def test_untrusted_event_text_is_rejected(self) -> None:
        text = self.SAFE + "      - run: echo '${{ github.event.pull_request.title }}'\n"
        findings = VALIDATE.validate_workflow("fixture.yml", text)
        self.assertIn("untrusted event text must not be interpolated into the workflow", {item.message for item in findings})

    def test_unapproved_action_and_explicit_token_are_rejected(self) -> None:
        text = self.SAFE + "      - uses: vendor/tool@1111111111111111111111111111111111111111\n      - run: echo '${{ github.token }}'\n"
        messages = {item.message for item in VALIDATE.validate_workflow("fixture.yml", text)}
        self.assertIn("action is outside the version 0.1 allowlist: vendor/tool", messages)
        self.assertIn("workflow must not reference the GitHub token explicitly", messages)

    def test_canonical_workflow_is_fingerprint_locked(self) -> None:
        findings = VALIDATE.validate_workflow(VALIDATE.CANONICAL_WORKFLOW, self.SAFE)
        self.assertIn("canonical workflow differs from its reviewed version 0.1 fingerprint", {item.message for item in findings})


if __name__ == "__main__":
    unittest.main()
