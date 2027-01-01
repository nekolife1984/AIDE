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
            '順番に進める場合の既定の順番は、依頼で対象Issueが示された順番（依頼順）とし、順番を変える場合は理由を進捗記録へ残す',
            '対象が条件で示され依頼で順番が示されない場合は、対象Issueの一覧を確定した時点の並びを既定の順番とし、その一覧と並びを進捗記録へ残す',
            '中断時に記録する「次に進める順番」も、この既定を起点に書く',
            '同じファイルや同じ文書の節を触るIssue同士は、原則として並列にせず順番に寄せる',
            '触る範囲が重なるか判断できない場合は、重なるものとして順番に寄せる',
            '先行Issueのマージ後に最新の`origin/main`を起点に着手し',
            '1件のマージと完了記録まで終えてから次へ進むことを基本とし、途中のIssueを飛ばして先へ進まない',
            '影響しない範囲を切り分けて明記した場合と、承認者の例外判断を記録した[例外着手](#停止条件と例外着手)の場合は、その範囲に限り着手できる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_parallel_assignment_and_conflicts(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 並列時の割り振りと競合回避',
            'Issueごとに異なる作業ブランチとリンク作業ツリーを割り当て、ブランチと作業ツリーをIssue間で共有しない',
            '同時に実装を進めるのは担当者・担当エージェント1人（1体）につき原則1件までとし、並列は担当を分けた場合に限る',
            '関所待ち（レビュー待ち・承認者待ち）のIssueは件数に数えず',
            'この移動は連続実行の「飛ばす」には当たらず',
            '戻る条件の正本は進捗記録とし、見取り図には`次にすること`と`待ち相手`と`滞留理由`で現在値だけを写す',
            '飛ばす場合は理由と戻る条件を進捗記録へ記録する（戻る条件の正本は進捗記録とし、見取り図には`次にすること`と`待ち相手`と`滞留理由`で現在値だけを写す）',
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
            '予定された関所での承認待ちは対象Issueだけを止める扱いとし、全体は止めない',
            '上限に達した場合は対象Issueを止め、見取り図の`待ち相手`を`承認者`にし、`次にすること`を続けるか止めるかの判断を仰ぐ内容へ書き換える',
            '上限を定めていない運用では、必須指摘が収束しないと判断した時点で同じ扱いにする',
            '見取り図の`待ち相手`と`滞留理由`（理由と日付）を更新し、`次にすること`を再開条件に沿った次の一手へ書き換える',
            '古い`次にすること`を残さない',
            '全体を止める場合は、未完了の対象Issueすべての見取り図の`待ち相手`を`承認者`にし、`滞留理由`を全体を止めた理由と日付に、`次にすること`も再開条件に沿った次の一手へ書き換える',
            'コメント記録は、全体を止めるきっかけになったIssueへ理由・済んだ範囲・残り・再開条件を残し、他の未完了Issueからはその記録へ参照できるようにする',
            '完了済みのIssueは停止記録と見取り図更新の対象から除く',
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
            'ここでいう先頭とは、記録した「次に進める順番」（既定は依頼順、依頼で順番が示されない場合は対象一覧を確定した時点の並び）で最初に来る未完了Issueを指す',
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
