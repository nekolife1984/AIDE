import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class IssuePRBodyContractTests(unittest.TestCase):
    def test_issue_body_guidance(self):
        text = (ROOT / '.agents/skills/aide-workflow/docs/02-issues.md').read_text(encoding='utf-8')
        for phrase in (
            '確認した現状の事実と困りごと', '推測と事実を分ける',
            '手段ではなく実現したい状態', '触る範囲と触らない範囲、影響範囲',
            '検証可能な条件に確認方法を添える',
            '非対象・依存／参考：該当する内容がなければ「なし」と明記する',
            '薄い例', '良い例', '関連コード・既存Issue・制約など対象の現状を確認',
            '依頼文の転記で済ませない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_issue_body_headings(self):
        text = (ROOT / '.agents/skills/aide-workflow/docs/02-issues.md').read_text(encoding='utf-8')
        lines = text.splitlines()
        for heading in ('背景', '目的', '対応', '完了条件'):
            with self.subTest(heading=heading):
                self.assertGreaterEqual(lines.count(f'## {heading}'), 3)
        for heading in ('非対象', '依存・参考'):
            with self.subTest(heading=heading):
                self.assertIn(f'## {heading}', lines)

    def test_workflow_requires_issue_body_guidance(self):
        text = (ROOT / '.agents/skills/aide-workflow/SKILL.md').read_text(encoding='utf-8')
        for phrase in (
            '背景・目的・対応・完了条件・非対象・依存／参考の6節',
            '起票前に現状を確認する', '依頼文の転記で済ませない',
            '背景が不要な場合は省略できる',
            '背景・目的・変更内容・検証・リスク／残課題・関連Issueの6節',
            '変更内容は転記で済ませず意味単位で書き',
            'コマンドまたは操作と実際の結果',
            '関連Issueは `Closes #<番号>` で参照する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_pr_body_guidance(self):
        text = (ROOT / '.agents/skills/aide-workflow/docs/04-workflow.md').read_text(encoding='utf-8')
        for phrase in (
            'PR単体で分かる最小限を書き、詳細はIssueを参照する',
            'ファイル一覧やコミットメッセージの転記で済ませず',
            'レビューできる粒度で意味単位で書く',
            '実行したコマンドまたは操作と実際の結果',
            'Issueの完了条件との対応',
            '未実施の検証は理由と残作業を記載する',
            '`<実行したコマンドまたは操作>` — <実際の結果>',
            'CI：<チェック名と状態／未設定／未実行と理由>',
            '影響範囲・未検証事項・残作業を書き、なければ「なし」と明記する',
            '関連Issue：`Closes #<番号>` で参照する',
            '薄い例', '良い例',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_pr_body_headings(self):
        text = (ROOT / '.agents/skills/aide-workflow/docs/04-workflow.md').read_text(encoding='utf-8')
        body = text.split('## PR本文\n', 1)[1].split('## レビュー指摘\n', 1)[0]
        lines = body.splitlines()
        for heading in ('変更内容', '検証', 'リスク・残課題'):
            with self.subTest(heading=heading):
                self.assertGreaterEqual(lines.count(f'## {heading}'), 3)
        for heading in ('背景', '目的', '関連Issue'):
            with self.subTest(heading=heading):
                self.assertIn(f'## {heading}', lines)
