"""Contract tests for skills-only installation and legacy bundle migration."""

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import unittest
from unittest import mock

from scripts import aide_install
from scripts.check_markdown_links import validate_repository, validate_text


ROOT = aide_install.REPO_ROOT
AIDE = Path(".agents/skills/aide")
DOCS = AIDE / "docs"
INIT_MD = AIDE / "references/init.md"
TEMPLATE = AIDE / "AGENTS.md.template"
PROJECT_TEMPLATE = AIDE / "project.json.template"
BASE_FIXTURES = Path(__file__).parent / "fixtures/legacy_bundle_8697941"
EARLIEST_FIXTURES = Path(__file__).parent / "fixtures/legacy_docs_71e41cc"


class SkillBundleTests(unittest.TestCase):
    def test_skills_alone_contain_all_guidance_and_resolve_links(self):
        self.assertEqual(
            sorted(path.name for path in (ROOT / DOCS).glob("*.md")),
            [
                "00_index.md", "01-branches.md", "02-issues.md", "03-project.md",
                "04-workflow.md", "05-quality.md", "06-security.md",
                "07-review.md", "08-commit-messages.md",
            ],
        )
        for relative in (AIDE / "SKILL.md", INIT_MD, TEMPLATE, PROJECT_TEMPLATE):
            self.assertTrue((ROOT / relative).is_file(), relative)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(ROOT / AIDE, root / AIDE)
            # The template is rendered from the repository root.
            template = (root / TEMPLATE).read_text(encoding="utf-8")
            generated = root / "AGENTS.md"
            generated.write_text(template.replace("### GitHub Project", "## GitHub Project")
                                 .replace("## AIDEの利用案内", "# AIDEの利用案内"), encoding="utf-8")
            self.assertEqual(validate_text(root, generated, template), [])
            errors, count = validate_repository(root)
            self.assertEqual(errors, [])
            self.assertEqual(count, 12)
            for path in [*root.glob(".agents/skills/**/*.md"), generated, root / TEMPLATE]:
                text = path.read_text(encoding="utf-8")
                # The historical exact-match AGENTS.md quotations are migration fixtures.
                if path == root / INIT_MD:
                    start = text.index("ルート `AGENTS.md` 全体として配布")
                    end = text.index("案内削除を依頼された場合", start)
                    text = text[:start] + text[end:]
                for old in (".agents/docs/", "docs/aide/", ".agents/templates/", "scripts/templates/project.json", "aide-init", "aide-workflow"):
                    self.assertNotIn(old, text, path)

    def test_neutral_template_and_package_manifest(self):
        value = json.loads((ROOT / PROJECT_TEMPLATE).read_text(encoding="utf-8"))
        self.assertEqual(value, aide_install.NEUTRAL_PROJECT_CONFIG)
        self.assertIs(type(value["schema_version"]), int)
        self.assertEqual(aide_install.source_path(".agents/project.json"), ROOT / PROJECT_TEMPLATE)
        manifest = set(aide_install.load_manifest())
        self.assertEqual(manifest, {
            *(path.relative_to(ROOT).as_posix() for path in (ROOT / DOCS).glob("*.md")),
            (AIDE / "SKILL.md").as_posix(), INIT_MD.as_posix(),
            TEMPLATE.as_posix(), PROJECT_TEMPLATE.as_posix(), ".agents/project.json", ".gitignore",
        })
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["files"]
        self.assertIn(AIDE.as_posix() + "/", package)
        self.assertNotIn(".agents/skills/aide-init/", package)
        self.assertNotIn(".agents/skills/aide-workflow/", package)
        self.assertNotIn(".agents/project.local.json", package)
        self.assertNotIn(".agents/project.json", package)
        self.assertNotIn(".agents/docs/", package)
        self.assertNotIn(".agents/templates/", package)
        self.assertNotIn("scripts/templates/project.json", package)

    def test_init_documents_placement_exclusive_creation_and_ignore_approval(self):
        skill = (ROOT / INIT_MD).read_text(encoding="utf-8")
        for section, contracts in {
            "## 実行前の配置確認": (
                "実体", ".agents/skills/aide/references/init.md", "運用文書9件",
                "通常ファイル", "symlink", "初期化を停止", "aideスキル",
            ),
            "## AGENTS.md案内の初期化": (
                "AGENTS.md.template", "排他的な作成", "明示承認", "上書きせず", "統合案",
            ),
            "### .gitignoreの確認": (
                "git check-ignore -q --no-index -- .agents/project.local.json",
                "重複追記しない", "その1行だけの排他的な新規作成案", "明示承認",
                "既存内容と権限", "適用直前", "symlink", "読み戻し",
                "今回の変更を戻し", "手動統合", "不変条件違反", "共有だけ",
            ),
            "### 中立Project設定ファイルの初期化": (
                "project.json.template", "排他的に作成", "不在なら未設定",
                "ローカル設定を先に検証", "GitHub照合", "mode `0600`",
                "不正・origin不一致", "変更計画への明示承認", "読み戻して",
                "通常の設定解決を再実行", "勝手にstage・commit・pushしない",
            ),
        }.items():
            body = skill.split(section, 1)[1].split("\n##", 1)[0]
            for contract in contracts:
                with self.subTest(section=section, contract=contract):
                    self.assertIn(contract, body)


class LegacyBundleTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def write(self, relative, content, mode=0o644):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        path.chmod(mode)
        return path

    def run_cli(self, flag):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = aide_install.main([str(self.root), flag])
        return code, output.getvalue()

    def snapshot(self):
        return {
            path.relative_to(self.root): (path.read_bytes(), stat.S_IMODE(path.stat().st_mode))
            for path in self.root.rglob("*") if path.is_file()
        }

    def register_skill_updates(self):
        # 同パス更新機構は現行世代ハッシュ未登録（#117）のため、テスト内でのみ
        # 旧配布内容のハッシュを登録して機構を検証する。
        contents = {
            ".agents/skills/aide/SKILL.md":
                (BASE_FIXTURES / ".agents/skills/aide-workflow/SKILL.md").read_bytes(),
            ".agents/skills/aide/references/init.md":
                (BASE_FIXTURES / ".agents/skills/aide-init/SKILL.md").read_bytes(),
        }
        hashes = {
            relative: (hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest(),)
            for relative, content in contents.items()
        }
        patcher = mock.patch.object(aide_install, "LEGACY_SKILL_SHA256", hashes)
        patcher.start()
        self.addCleanup(patcher.stop)
        return contents

    def staged_legacy_content(self, name):
        content = (EARLIEST_FIXTURES / name).read_bytes().replace(b"\r\n", b"\n")
        if name == "00_index.md":
            content = content.replace(b"../skills/", b"../../skills/")
        return content

    def test_hashes_match_frozen_distributions(self):
        base_docs = BASE_FIXTURES / ".agents/docs/aide"
        names = sorted(path.name for path in (ROOT / DOCS).glob("*.md"))
        self.assertEqual(len(names), 9)
        self.assertEqual(sorted(path.name for path in EARLIEST_FIXTURES.glob("*.md")), names)
        self.assertEqual(sorted(path.name for path in base_docs.glob("*.md")), names)
        expected = {}
        for name in names:
            expected[f".agents/docs/{name}"] = {
                hashlib.sha256((EARLIEST_FIXTURES / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
            }
            expected[f".agents/docs/aide/{name}"] = {
                hashlib.sha256((base_docs / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                hashlib.sha256(self.staged_legacy_content(name)).hexdigest(),
            }
        template = ".agents/templates/aide/AGENTS.md.template"
        expected[template] = {hashlib.sha256((BASE_FIXTURES / template).read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
        self.assertEqual(
            {relative: set(hashes) for relative, hashes in aide_install.LEGACY_FILE_SHA256.items()},
            expected,
        )
        # 配布ファイルを変更した世代ごとに直前世代のハッシュを登録し、
        # 未編集の旧版をインストーラー再実行で更新できる（#122、#130）。
        fixtures = Path(__file__).parent / "fixtures"
        skill_files = (
            ".agents/skills/aide/SKILL.md",
            ".agents/skills/aide/docs/00_index.md",
            ".agents/skills/aide/docs/02-issues.md",
            ".agents/skills/aide/docs/03-project.md",
            ".agents/skills/aide/docs/04-workflow.md",
            ".agents/skills/aide/docs/07-review.md",
            ".agents/skills/aide/references/init.md",
        )
        expected_skill = {}
        for generation in ("legacy_1f0d2da", "legacy_f443e29", "legacy_091d92f",
                           "legacy_82f9113", "legacy_88b2aa5", "legacy_147fbfb", "legacy_152fc59",
                           "legacy_e05c885", "legacy_069b748", "legacy_0262bbb", "legacy_a41c460",
                           "legacy_e15f69b", "legacy_d33acf2", "legacy_5cd90ee", "legacy_b84028f", "legacy_eaed103", "legacy_bec9aa5", "legacy_55aa8d9"):
            for relative in skill_files:
                digest = hashlib.sha256(
                    (fixtures / generation / relative).read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                current = hashlib.sha256(
                    (ROOT / relative).read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                if digest != current:
                    expected_skill.setdefault(relative, set()).add(digest)
        self.assertEqual(
            {relative: set(hashes) for relative, hashes in aide_install.LEGACY_SKILL_SHA256.items()},
            expected_skill,
        )

    def test_staged_legacy_migration_updates_unedited_documents(self):
        for fixture in EARLIEST_FIXTURES.glob("*.md"):
            self.write(f".agents/docs/aide/{fixture.name}", self.staged_legacy_content(fixture.name).replace(b"\n", b"\r\n"), 0o640)
        before = self.snapshot()
        code, output = self.run_cli("--dry-run")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.snapshot(), before)
        for old in before:
            new = aide_install.LEGACY_FILES[old.as_posix()]
            self.assertIn(f"[移動（旧配布内容を更新: {old}）] {new}", output)
        code, output = self.run_cli("--apply")
        self.assertEqual(code, 0, output)
        for old in before:
            new = aide_install.LEGACY_FILES[old.as_posix()]
            self.assertFalse((self.root / old).exists())
            self.assertEqual((self.root / new).read_bytes(), (ROOT / new).read_bytes())
            self.assertEqual(stat.S_IMODE((self.root / new).stat().st_mode), 0o640)
        installed = self.snapshot()
        for flag in ("--dry-run", "--apply"):
            code, output = self.run_cli(flag)
            self.assertEqual(code, 0, output)
            self.assertEqual(self.snapshot(), installed)

    def test_edited_staged_legacy_document_is_preserved(self):
        old = ".agents/docs/aide/03-project.md"
        content = (EARLIEST_FIXTURES / "03-project.md").read_bytes() + b"\nCustom note\n"
        self.write(old, content)
        code, output = self.run_cli("--apply")
        self.assertEqual(code, 0, output)
        new = aide_install.LEGACY_FILES[old]
        self.assertIn(f"[移動（配布内容に差分あり: {old}）] {new}", output)
        self.assertEqual((self.root / new).read_bytes(), content)
        self.assertFalse((self.root / old).exists())

    def test_unedited_base_bundle_migrates_to_current_distribution_and_reruns(self):
        fixtures = [
            *(BASE_FIXTURES / ".agents/docs/aide").glob("*.md"),
            BASE_FIXTURES / ".agents/templates/aide/AGENTS.md.template",
        ]
        for fixture in fixtures:
            old = fixture.relative_to(BASE_FIXTURES).as_posix()
            self.write(old, fixture.read_bytes().replace(b"\n", b"\r\n"), 0o640)
        before = self.snapshot()
        code, output = self.run_cli("--dry-run")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.snapshot(), before)
        code, output = self.run_cli("--apply")
        self.assertEqual(code, 0, output)
        for old in before:
            new = aide_install.LEGACY_FILES[old.as_posix()]
            self.assertFalse((self.root / old).exists())
            self.assertEqual((self.root / new).read_bytes(), (ROOT / new).read_bytes())
            self.assertEqual(stat.S_IMODE((self.root / new).stat().st_mode), 0o640)
        self.assertNotIn(b"scripts/templates/project.json", (self.root / DOCS / "03-project.md").read_bytes())
        installed = self.snapshot()
        for flag in ("--dry-run", "--apply"):
            code, output = self.run_cli(flag)
            self.assertEqual(code, 0, output)
            self.assertEqual(self.snapshot(), installed)

    def test_latest_legacy_generation_wins_and_links_are_rewritten(self):
        earliest = ".agents/docs/01-branches.md"
        latest = ".agents/docs/aide/01-branches.md"
        new = aide_install.LEGACY_FILES[latest]
        self.write(earliest, (EARLIEST_FIXTURES / "01-branches.md").read_bytes())
        edited = b"# Custom\n[Guide](../../../guide.md)\n"
        self.write(latest, edited, 0o640)
        self.write("guide.md", b"# Guide\n")
        old_template = ".agents/templates/aide/AGENTS.md.template"
        template = (BASE_FIXTURES / old_template).read_bytes() + b"\nCustom note\n"
        self.write(old_template, template)
        # Both old-version skills are upgraded, even if line endings differ.
        skill_contents = self.register_skill_updates()
        for relative, content in skill_contents.items():
            self.write(relative, content.replace(b"\n", b"\r\n"), 0o640)
        before = self.snapshot()
        code, output = self.run_cli("--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn(f"[移動（配布内容に差分あり: {latest}）] {new}", output)
        self.assertIn(f"[旧配置の削除対象] {earliest}", output)
        self.assertEqual(self.snapshot(), before)
        code, output = self.run_cli("--apply")
        self.assertEqual(code, 0, output)
        self.assertFalse((self.root / earliest).exists())
        self.assertFalse((self.root / latest).exists())
        moved = self.root / new
        self.assertEqual(moved.read_bytes(), edited.replace(b"../../../guide", b"../../../../guide"))
        self.assertEqual(stat.S_IMODE(moved.stat().st_mode), before[Path(latest)][1])
        self.assertFalse((self.root / old_template).exists())
        self.assertTrue((self.root / TEMPLATE).read_bytes().endswith(b"Custom note\n"))
        self.assertEqual(
            (self.root / TEMPLATE).read_bytes(),
            template.replace(b".agents/docs/aide/", b".agents/skills/aide/docs/")
            .replace(b".agents/skills/aide-workflow/SKILL.md", b".agents/skills/aide/SKILL.md")
            .replace(b".agents/skills/aide-init/SKILL.md", b".agents/skills/aide/references/init.md"),
        )
        for relative in skill_contents:
            self.assertEqual((self.root / relative).read_bytes(), (ROOT / relative).read_bytes())
            self.assertEqual(stat.S_IMODE((self.root / relative).stat().st_mode), before[Path(relative)][1])

    def test_all_known_base_duplicates_are_removed_with_crlf_normalization(self):
        for relative in aide_install.LEGACY_FILES:
            fixture = BASE_FIXTURES / relative
            if not fixture.is_file():
                continue
            new = aide_install.LEGACY_FILES[relative]
            self.write(relative, fixture.read_bytes().replace(b"\n", b"\r\n"))
            self.write(new, (ROOT / new).read_bytes())
        code, output = self.run_cli("--apply")
        self.assertEqual(code, 0, output)
        for relative in aide_install.LEGACY_FILES:
            self.assertFalse((self.root / relative).exists(), relative)

    def test_conflicting_older_duplicate_and_edited_skill_stop_all_writes(self):
        earliest = ".agents/docs/01-branches.md"
        latest = ".agents/docs/aide/01-branches.md"
        self.write(earliest, b"# Edited old file\n")
        self.write(latest, (BASE_FIXTURES / latest).read_bytes())
        known_duplicate = ".agents/docs/aide/02-issues.md"
        self.write(known_duplicate, (BASE_FIXTURES / known_duplicate).read_bytes())
        new = aide_install.LEGACY_FILES[known_duplicate]
        self.write(new, (ROOT / new).read_bytes())
        skill = (AIDE / "SKILL.md").as_posix()
        self.write(skill, (ROOT / skill).read_bytes() + b"\nUser edit\n")
        before = self.snapshot()
        for flag in ("--dry-run", "--apply"):
            code, output = self.run_cli(flag)
            self.assertEqual(code, 1, output)
            self.assertIn(f"[競合（旧配置を保持）] {earliest}", output)
            self.assertIn(f"[競合] {skill}", output)
            self.assertIn(f"[削除候補（競合のため未適用）] {known_duplicate}", output)
            self.assertEqual(self.snapshot(), before)

    def test_unknown_or_edited_base_duplicates_conflict(self):
        for relative, content in (
            (".agents/docs/00_index.md", b"# Unknown version\n"),
            (".agents/templates/aide/AGENTS.md.template", b"# Edited template\n"),
        ):
            self.write(relative, content)
            new = aide_install.LEGACY_FILES[relative]
            self.write(new, (ROOT / new).read_bytes())
        before = self.snapshot()
        for flag in ("--dry-run", "--apply"):
            code, output = self.run_cli(flag)
            self.assertEqual(code, 1, output)
            self.assertEqual(output.count("[競合（旧配置を保持）]"), 2)
            self.assertEqual(self.snapshot(), before)

    @unittest.skipIf(os.name == "nt", "POSIX mode contract")
    def test_delete_failure_restores_previously_deleted_files_and_updated_skills(self):
        deleted = ".agents/docs/aide/01-branches.md"
        failure = ".agents/docs/aide/02-issues.md"
        for relative in (deleted, failure):
            self.write(relative, (BASE_FIXTURES / relative).read_bytes(), 0o640)
            new = aide_install.LEGACY_FILES[relative]
            self.write(new, (ROOT / new).read_bytes())
        skill_contents = self.register_skill_updates()
        for relative, content in skill_contents.items():
            self.write(relative, content, 0o600)
        before = self.snapshot()
        real_unlink = Path.unlink

        def fail_unlink(path, *args, **kwargs):
            if path == self.root / failure:
                self.assertFalse((self.root / deleted).exists())
                for skill in skill_contents:
                    self.assertEqual((self.root / skill).read_bytes(), (ROOT / skill).read_bytes())
                raise PermissionError("simulated old-file removal failure")
            return real_unlink(path, *args, **kwargs)

        with mock.patch.object(Path, "unlink", fail_unlink):
            code, output = self.run_cli("--apply")
        self.assertEqual(code, 2, output)
        self.assertIn("ロールバックしました", output)
        self.assertEqual(self.snapshot(), before)

    @unittest.skipIf(os.name == "nt", "POSIX mode contract")
    def test_skill_update_failure_restores_first_skill(self):
        skill_contents = self.register_skill_updates()
        skills = list(skill_contents)
        for relative, content in skill_contents.items():
            self.write(relative, content, 0o640)
        before = self.snapshot()
        real_replace = aide_install.replace_skill

        def fail_update(path, expected, replacement, mode):
            if path == self.root / skills[1]:
                self.assertEqual((self.root / skills[0]).read_bytes(), (ROOT / skills[0]).read_bytes())
                raise OSError("simulated skill update failure")
            return real_replace(path, expected, replacement, mode)

        with mock.patch.object(aide_install, "replace_skill", fail_update):
            code, output = self.run_cli("--apply")
        self.assertEqual(code, 2, output)
        self.assertIn("ロールバックしました", output)
        self.assertEqual(self.snapshot(), before)
