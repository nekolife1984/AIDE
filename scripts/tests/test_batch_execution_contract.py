import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AIDE = ROOT / '.agents/skills/aide'


def read(relative):
    return (AIDE / relative).read_text(encoding='utf-8')


class BatchExecutionContractTests(unittest.TestCase):
    def test_gates_per_issue_and_no_automation(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '## 複数Issueの連続・並列実行',
            '着手判定・独立レビュー・マージなどの関所はIssueごとに通し、まとめて省略しない',
            '実行の自動化そのもの（統括エージェント、スケジューラー、ボット等）はAIDEに入れず、ここでは回し方の決まりだけを定める',
            '対象Issueの一覧と終了境界が明示された範囲だけを進める',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_ordering_rules(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 順番の決め方',
            '依存関係のあるIssueは、依存先がマージされ完了するまで依存元の着手判定で`Ready`へ上げない',
            '依存の無いIssue同士は並列に進めてよい',
            '同じファイルや同じ文書の節を触るIssue同士は、原則として並列にせず順番に寄せる',
            '触る範囲が重なるか判断できない場合は、重なるものとして順番に寄せる',
            '先行Issueのマージ後に最新の`origin/main`を起点に着手し',
            '1件のマージと完了記録まで終えてから次へ進むことを基本とし、途中のIssueを飛ばして先へ進まない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_parallel_assignment_and_conflicts(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 並列時の割り振りと競合回避',
            'Issueごとに異なる作業ブランチとリンク作業ツリーを割り当て、ブランチと作業ツリーをIssue間で共有しない',
            '同時に`In progress`にするのは担当者・担当エージェント1人（1体）につき原則1件までとし、並列は担当を分けた場合に限る',
            '後からマージする側の担当が、最新の`origin/main`へ追随して競合を解消する',
            '解消で差分の内容が変わった場合は、最終差分の独立レビューをやり直し',
            '競合解消のために先行Issueの変更を上書き・破棄しない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_stop_conditions(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 関所で止める条件',
            '次の場合は、対象Issueだけを止め、依存も触る範囲も重ならない他のIssueは進めてよい',
            '次の場合は、全体を止めて依頼者へ報告し、指示を待つ',
            'セキュリティ通知など、リポジトリ全体や認証・権限に関わる停止条件に当たった場合',
            '止める範囲が対象Issueだけか全体か判断できない場合',
            '止めたIssueのコメントに理由・済んだ範囲・残り・再開条件を記録し',
            '止めたIssueの関所を、他のIssueの承認やレビュー結果で代用しない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_interrupt_and_resume(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 中断と再開',
            '全体の進み具合が分かる記録を残す',
            '対象Issueの一覧、各Issueの状態（完了／進行中／未着手／停止中とその理由）、次に進める順番を書く',
            '記録を鵜呑みにせず、Issue・PR・Projectの実状態とRepositoryのremote・作業ツリーを照らしてから続きを進める',
            '記録と実状態が食い違う場合は、実状態を正として記録を更新してから進める',
            '完了済みのIssueを再実行せず、未完了のIssueは止まっていた関所から再開する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_entry_skill_and_index_reference(self):
        skill = read('SKILL.md')
        self.assertIn(
            '| 複数Issueの連続・並列実行 | [複数Issueの連続・並列実行](docs/04-workflow.md#複数issueの連続並列実行) |',
            skill,
        )
        index = read('docs/00_index.md')
        self.assertIn('着手判定・複数Issueの連続・並列実行・承認記録と失効条件', index)


if __name__ == '__main__':
    unittest.main()
