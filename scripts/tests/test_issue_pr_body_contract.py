import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class IssuePRBodyContractTests(unittest.TestCase):
    def test_issue_body_guidance(self):
        text = (ROOT / '.agents/skills/aide/docs/02-issues.md').read_text(encoding='utf-8')
        for phrase in (
            '確認した現状の事実と困りごと', '推測と事実を分ける',
            '手段ではなく実現したい状態', '触る範囲と触らない範囲、影響範囲',
            '検証可能な条件に確認方法を添える',
            '背景が不要な場合は省略できる',
            '「対応」の触らない範囲は変更対象の境界を示し、'
            '「非対象」は今回の作業自体に含めない事項を示す',
            '非対象・依存／参考：該当する内容がなければ「なし」と明記する',
            '薄い例', '良い例', '関連コード・既存Issue・制約など対象の現状を確認',
            '依頼文の転記で済ませない',
            '件数を書く場合は、件数だけでなく中身の一覧か内訳も一緒に書く',
            '一覧が長い場合は、種類ごとの内訳と、詳細の置き場所',
            '判断に必要な内容がIssue本文だけで分かる形にし、件数の根拠を本文の外だけに置かない',
            '一覧や内訳を示せない件数は、根拠が確認できないものとして扱い、判断の根拠にしない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_issue_body_headings(self):
        text = (ROOT / '.agents/skills/aide/docs/02-issues.md').read_text(encoding='utf-8')
        body = text.split('## Issue本文\n', 1)[1].split('## コメントの書き方\n', 1)[0]
        example_headings = ('背景', '目的', '対応', '完了条件')
        self.assert_body_headings(body, (
            example_headings + ('非対象', '依存・参考'),
            example_headings,
            example_headings,
        ))

    def test_workflow_requires_issue_body_guidance(self):
        text = (ROOT / '.agents/skills/aide/SKILL.md').read_text(encoding='utf-8')
        for phrase in (
            '背景・目的・対応・完了条件・非対象・依存／参考の6節',
            '起票前に現状を確認する', '依頼文の転記で済ませない',
            '背景が不要な場合は省略できる',
            '背景・目的・変更内容・検証・リスク／残課題・関連Issueの6節',
            '変更内容は転記で済ませず意味単位で書き',
            'コマンドまたは操作と実際の結果',
            '関連Issueは `Closes #<番号>` で参照する',
            'Project登録まで行う',
            'Issue作成のみの依頼では着手許可を待つ',
            'Statusと見取り図の項目（次にすること・待ち相手）を同期する',
            'PR提出までの依頼ならここで止め',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_pr_body_guidance(self):
        text = (ROOT / '.agents/skills/aide/docs/04-workflow.md').read_text(encoding='utf-8')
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
            'PR作成前の独立レビュー結果は、PR本文に代用・転記せず',
            '薄い例', '良い例',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_pr_body_headings(self):
        text = (ROOT / '.agents/skills/aide/docs/04-workflow.md').read_text(encoding='utf-8')
        body = text.split('## PR本文\n', 1)[1].split('## レビュー指摘\n', 1)[0]
        example_headings = ('変更内容', '検証', 'リスク・残課題')
        self.assert_body_headings(body, (
            ('背景', '目的') + example_headings + ('関連Issue',),
            example_headings,
            example_headings,
        ))

    def assert_body_headings(self, body, expected_headings):
        blocks = re.findall(r'^```markdown[ \t]*\n(.*?)^```[ \t]*$', body, re.MULTILINE | re.DOTALL)
        self.assertGreaterEqual(len(blocks), len(expected_headings))
        for name, block, headings in zip(('テンプレート', '薄い例', '良い例'), blocks, expected_headings):
            for heading in headings:
                with self.subTest(block=name, heading=heading):
                    self.assertIn(f'## {heading}', block.splitlines())
