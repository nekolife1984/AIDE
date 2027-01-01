import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AIDE = ROOT / '.agents/skills/aide'


def read(relative):
    return (AIDE / relative).read_text(encoding='utf-8')


class ApprovalRecordContractTests(unittest.TestCase):
    def test_gates_and_record_requirement(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '## 承認の関所と記録',
            '着手前の仕様確認（着手）、マージ前の確認（マージ）、リリース前の確認（リリース）を基本とし',
            '推奨指摘（[レビュールール](07-review.md#指摘の区分)の提案）の実施可否、決まりから外れる例外判断、実行リスク確認や権限確認で止まった操作の了承も承認の対象にする',
            '承認は、対象の版へ結び付けて記録する',
            '記録がIssueまたはPRに残るまでは承認済みとして扱わず',
            '`待ち相手`も`承認者`のままにする',
            '会話で得た承認も、後から照合できるよう次の定型で記録してから後続工程へ進む',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_record_format_fields(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 承認記録の定型',
            '## 承認記録（YYYY-MM-DD）',
            '- 承認者：<名前またはアカウント>',
            '- 日時：<YYYY-MM-DD HH:MM、タイムゾーン>',
            '- 何を：<着手／推奨実施／マージ／リリース／例外判断／実行リスク確認の了承>',
            '- 対象：<対象の版。下記の結び付けに従う>',
            '- 条件・範囲：<承認が及ぶ範囲、成立条件、含まないもの。なければ「なし」>',
            '- 記録者：<承認者本人／代理記録した担当と、承認を受けた経路>',
            '承認していないものを承認済みと書かない',
            '代理記録では承認者の判断を要約し、条件や留保を落とさない',
            'AIが承認記録を代理記録する場合は、[AIによるコメント](02-issues.md#aiによるコメント)の表示をコメント冒頭に付ける',
            '過去の承認記録は書き換えない',
            '撤回・条件変更・再承認は新しい記録として追記し、どの記録を置き換えるかを示す',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_binding_and_record_destination_per_gate(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '| 着手 | Issue番号、Issue本文の最終更新日時、目的・完了条件・非対象の要点。仕様リビジョンがある場合はその項目IDとリビジョン | Issueコメント |',
            '| 推奨実施 | 実施する推奨指摘の特定（レビュー記録への参照と指摘の要約）、実施前の対象コミットの完全なSHA | Issueコメント。PR上の提案はPRコメント、またはコメントのみのPRレビュー（Approveにしない） |',
            '| マージ | PR番号、headの完全なSHA。必要に応じてbaseの完全なSHA | PRレビュー（Approve）またはPRコメント。PR作成前の条件付き承認はIssueコメント |',
            '| リリース | リリース対象の完全なSHA、タグ名（作成済みの場合） | Issueコメント |',
            '| 例外判断 | 例外を認める対象と、その版を特定する識別子（Issue番号とIssue本文の最終更新日時、仕様の項目IDとリビジョン、対象コミットの完全なSHAのうち該当するもの） | Issueコメント |',
            '推奨実施の承認をApproveで記録しない',
            'Approveはマージ承認として数えられ、実施で差分が変わった後も残ると、失効したはずの承認でマージできてしまうためである',
            'PR本文は編集で版が動くため、承認記録の置き場所にしない',
            'PR本文へ承認の有無を書く場合は、承認記録へのリンクだけを置く',
            '仕様リビジョンは、仕様を管理する側（TORAなど）の項目IDとリビジョンをそのまま参照し、AIDE側で別の版番号を作らない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_expiry_conditions(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '### 承認の失効と再確認',
            '承認は、記録した対象の版と条件・範囲に対してだけ有効である',
            '古い承認を使わず、承認者へ再確認して新しい承認記録を残す',
            '対象コミットが変わり、差分の内容が変わった場合',
            'Issue本文の目的・完了条件・非対象が実質的に変わった場合',
            '仕様リビジョンが進み、承認した内容と食い違う場合',
            '承認の条件・前提（利用文脈、[危険度](03-project.md#危険度の判定)、影響範囲など）が変わった場合、または承認の範囲を超える変更が加わった場合',
            '承認者が承認を撤回した場合',
            '変更が承認範囲の一部に限る場合は、その部分だけを再確認し、残りの承認は有効なままにできる',
            '範囲が広がった場合は、広がった分は未承認として扱う',
            '再確認が要るか判断できない場合は、失効したものとして再確認する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_changes_not_requiring_reconfirmation(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '失効しないのは、対象の版と条件・範囲が実質的に変わらない変更だけであり、上の失効条件のいずれかに当たる場合は失効を優先する',
            'ただし、条件付き承認として許容する変更の範囲と成立条件を承認記録に明記した場合は、その範囲内の変更では失効しない（下記の条件付き承認の決まりに従う）',
            '次の変更は、対象の版と条件・範囲が実質的に変わらないため、再確認を要しない',
            '誤字・書式・リンクの修正など、意味を変えない編集',
            '進捗・レビュー・承認など記録の追記',
            '完了条件のチェック状態だけの更新',
            '差分の内容が同一であることを確認できるbaseへの追随',
            '差分が同一であることの確認を記録に残す',
            '条件付き承認として、許容する変更の範囲と成立条件を承認記録に明記した場合は、その範囲内の変更では失効しない',
            '範囲や条件を明記していない承認は、記録した版そのものへの承認として扱う',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_recommendation_implementation_and_rereview_scope(self):
        workflow = read('docs/04-workflow.md')
        review = read('docs/07-review.md')
        for phrase in (
            '### 推奨実施と再レビュー',
            '実施後の再レビューで出る新規推奨指摘の扱いを条件・範囲へ明記する',
            '「新規推奨指摘は記録して後回しにし、必須指摘が0件ならマージまで進める」と明記した承認は、その扱いまでを範囲に含み、実施による差分の変更で失効しない',
            'この明記がない場合、新規推奨指摘の実施は別の承認を要し、実施前のマージ承認は実施後の差分へそのまま使えない',
            '再レビューで新規の必須指摘が出た場合は、承認の範囲外として止まり',
        ):
            with self.subTest(file='docs/04-workflow.md', phrase=phrase):
                self.assertIn(phrase, workflow)
        for phrase in (
            '## 推奨実施の承認と再レビュー',
            '[承認記録の定型](04-workflow.md#承認記録の定型)で記録する',
            '新規推奨指摘はレビュー記録へ残して後回しにし、必須指摘が0件であれば承認済みのマージを進める',
            '上記の明記がない承認では、新規推奨指摘の実施は範囲外であり、実施する場合は別の承認を要する',
            '再レビューで新規の必須指摘が出た場合は、承認の範囲外として止まる',
            '[承認の失効と再確認](04-workflow.md#承認の失効と再確認)に従って再確認する',
        ):
            with self.subTest(file='docs/07-review.md', phrase=phrase):
                self.assertIn(phrase, review)

    def test_references_from_other_documents(self):
        expectations = {
            'docs/02-issues.md': (
                '| 承認 | 承認者、日時、何を、対象の版、条件・範囲 | [開発フロー](04-workflow.md#承認記録の定型) |',
            ),
            'docs/00_index.md': (
                '起票から完了まで、着手判定・複数Issueの連続・並列実行・承認記録と失効条件',
            ),
            'SKILL.md': (
                '[承認記録](docs/04-workflow.md#承認の関所と記録)',
                '承認は対象の版へ結び付けて記録し、対象が変わって失効した承認は使わず再確認する',
            ),
        }
        for relative, phrases in expectations.items():
            text = read(relative)
            for phrase in phrases:
                with self.subTest(file=relative, phrase=phrase):
                    self.assertIn(phrase, text)


if __name__ == '__main__':
    unittest.main()
