import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AIDE = ROOT / '.agents/skills/aide'


def read(relative):
    return (AIDE / relative).read_text(encoding='utf-8')


class FollowupIssueContractTests(unittest.TestCase):
    def test_followup_issue_at_split_time(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '### 変更単位の分割と後続Issue',
            '後続単位の実施が分かっている場合は、分割を決めた時点で後続単位をIssue化する',
            '後続単位が3つ以上ある場合も、実施が分かっているものはすべてIssue化する',
            '背景に、分割の経緯と先行単位のIssue番号を書く',
            '依存／参考に、前提（先行単位の完了など、着手前にそろうべき条件）と、先行単位にブロックされる関係を書く',
            '後続IssueはProjectの`Backlog`へ登録し、先行単位にブロックされる関係をIssue間に設定する',
            '`待ち相手`に`外部依存`、`滞留理由`に先行単位待ちであることと日付を書き',
            'ブロック関係を設定する手段が対象ホストにない場合は、依存／参考への明記と見取り図の`待ち相手`・`滞留理由`を代替の記録とし',
            '実施が未定の案はIssue化しない',
            '目的も前提も書けないものは、実施未定の案として扱う',
            '後続単位の範囲が変わった場合は、変更が分かった時点でIssue本文を更新し、遅くとも先行単位の完了時と後続Issueの着手判定の前には本文を現状に合わせる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_entry_skill_mentions_followup_issue(self):
        text = read('SKILL.md')
        self.assertIn(
            '変更単位を分けて後続単位の実施が分かっている場合は、分割を決めた時点で後続単位もIssue化して`Backlog`へ登録し、先行単位にブロックされる関係を付ける',
            text,
        )


if __name__ == '__main__':
    unittest.main()
