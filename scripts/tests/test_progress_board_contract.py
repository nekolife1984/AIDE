import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AIDE = ROOT / '.agents/skills/aide'


def read(relative):
    return (AIDE / relative).read_text(encoding='utf-8')


class ProgressBoardContractTests(unittest.TestCase):
    def test_five_fields_have_place_type_and_meaning(self):
        text = read('docs/03-project.md')
        for phrase in (
            '## 進捗の見取り図',
            '5項目をProjectのカスタムフィールドで持ち',
            '履歴の正本はIssueの進捗・レビュー・承認の記録であり、フィールドは現在値の写しである',
            '記録と食い違う場合は記録を正としてフィールドを直す',
            'Issue本文へ進捗の定型欄は置かない',
            '進捗のたびに書き換えると承認の対象の版が動くためである',
            '| `次にすること` | テキスト |',
            '空欄は次が未定であり、滞留候補として扱う',
            '| `待ち相手` | 単一選択 | `なし`／`実装担当`／`レビュー担当`／`承認者`／`外部依存`',
            '| `滞留理由` | テキスト |',
            '進んでいる間は空欄にする',
            '| `レビュー回数` | 数値 |',
            '初回を1とし、再レビューのたびに1増やす。未実施は空欄にする',
            '同一Revision・同一ラウンドを複数の手段・担当者が確認した場合も1回と数える',
            'PR上の通常のレビューコメントの往復は数えない',
            '| `危険度` | 単一選択 | `高`／`中`／`低`',
            '空欄は未判定であり、`低`とみなさない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_waiting_party_meaning_and_resolution(self):
        text = read('docs/03-project.md')
        for phrase in (
            '### 待ち相手の意味と解消',
            '`承認者`：人の判断・承認待ちである',
            '仕様の確定、推奨指摘の実施可否、マージ、リリース、例外判断',
            '`外部依存`：依存Issue、外部サービス、第三者の対応待ちである',
            '依存関係そのものはIssue間に設定し、この項目で代用しない',
            '完了・中止以外では`なし`にしない',
            '`承認者`待ちは、承認の記録がIssueまたはPRに残った時点で解消し、承認を受けた側が待ち相手を次の主体へ移す',
            '承認の記録が残るまでは`承認者`待ちのままにする',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_risk_levels_are_defined_from_context(self):
        text = read('docs/03-project.md')
        for phrase in (
            '### 危険度の判定',
            '利用文脈（想定ユーザー、動作環境、扱うデータの性質）と影響の可逆性から判定する',
            '`高`、`中`、`低`の順に条件へ当てはめ、最初に当たった区分とする',
            '複数区分の条件に当たる場合は高い方を採る',
            '条件に当たるか判断できない場合は、確認できるまで当たるものとして高い方を採る',
            '個人情報・認証情報・金銭に関するデータや法規制が絡む',
            '外部アクセスがあり、第三者のデータや環境へ影響しうる（不特定多数向けの公開サービスなど）',
            '公開・外部送信・削除・課金など不可逆な操作を含む',
            '本番環境や実データに触る',
            '公開配布そのものは`高`の理由にしない',
            '配布先で外部アクセスがあり、第三者のデータや環境へ影響しうる場合に`高`とする',
            '`中`：`高`に当たらず、次のいずれかに当たる',
            '特定多数・組織内など限定された利用で、複数利用者や共有データへ影響する',
            '公開配布で複数利用者へ影響するが、各自の環境で完結し、履歴・バックアップ・再生成で回復できる',
            'セキュリティ・認証・公開範囲に関する案内を変える文書変更である',
            '`低`：`高`・`中`のいずれにも当たらない場合の残余区分とする',
            '個人・ローカル限定で本人と本人のデータの範囲で完結し、履歴・バックアップ・再生成で回復できる変更が該当する',
            '実行時の振る舞いを変えない文書・テンプレートのみの変更も、`高`・`中`の条件に当たらない場合に限り`低`とし、当たる場合はそちらの区分を優先する',
            '危険度は起票時、遅くとも着手判定までに、起票者または判定者が付ける',
            'レビュー依頼で明示する利用文脈と一致させ、利用文脈が変わった場合は見直す',
            '区分ごとに強める確認の内容は着手判定とレビューの決まりに従い、ここでは区分の意味だけを定める',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_update_milestones_and_owners(self):
        text = read('docs/03-project.md')
        for phrase in (
            '### 更新の節目と担い手',
            '状態を変えた側が、その節目の記録と同じタイミングで、変わった項目だけを更新し、読み戻して確認する',
            '| 起票・登録 | 起票者 |',
            '| `Ready`への遷移 | 判定者 | `危険度`を確定して空欄にしない',
            '| 着手 | 実装担当 |',
            '| レビュー依頼 | 実装担当 |',
            '| レビュー記録 | 記録者 | `レビュー回数`を記録済みの回数に合わせる',
            '| 承認依頼 | 依頼者 |',
            '| 承認記録 | 承認を受けた側 |',
            '| PR作成 | 作成者 |',
            '| 中断 | 中断者 |',
            '| 再開 | 再開者 | 記録と照合して古い項目を直し',
            '| 完了 | 完了者 | `待ち相手`に`なし`',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_milestone_rows_fix_updated_fields(self):
        # 節目行ごとに、更新する項目まで契約として固定する（#123推奨5）。
        text = read('docs/03-project.md')
        section = text.split('### 更新の節目と担い手', 1)[1].split('### ', 1)[0]
        rows = {}
        for line in section.splitlines():
            if line.startswith('| ') and ' | ' in line:
                cells = [cell.strip() for cell in line.strip('|').split('|')]
                if len(cells) == 3 and cells[0] not in ('節目', '---'):
                    rows[cells[0]] = cells[2]
        expected = {
            '起票・登録': ('`危険度`', '`次にすること`', '`待ち相手`', '`滞留理由`に着手判定待ちと日付'),
            '`Ready`への遷移': ('`危険度`を確定して空欄にしない', '`次にすること`', '`待ち相手`に`実装担当`', '`滞留理由`を空欄にする', '着手待ちと日付'),
            '着手': ('`次にすること`', '`待ち相手`に`実装担当`', '`滞留理由`を空欄にする'),
            'レビュー依頼': ('`次にすること`に「独立レビュー」', '`待ち相手`に`レビュー担当`', '`滞留理由`にレビュー依頼と日付'),
            'レビュー記録': ('`レビュー回数`を記録済みの回数に合わせる', '`次にすること`', '`待ち相手`', '`滞留理由`を空欄にする'),
            '承認依頼': ('`次にすること`', '`待ち相手`に`承認者`', '`滞留理由`に依頼内容と日付'),
            '承認記録': ('`次にすること`', '`待ち相手`を次の主体へ移す', '`滞留理由`は次の待ちが始まる場合は待ちの理由と日付を書き、そうでなければ空欄にする'),
            'PR作成': ('`次にすること`', '`待ち相手`', '`滞留理由`に確認待ちの理由と日付'),
            '中断': ('`次にすること`に再開時の最初の一手', '`待ち相手`', '`滞留理由`に中断理由と日付'),
            '再開': ('古い項目を直し', '`滞留理由`を空欄にしてから着手する'),
            '完了': ('`待ち相手`に`なし`', '`次にすること`と`滞留理由`を空欄にする', '`レビュー回数`と`危険度`は残す'),
            '中止': ('`待ち相手`に`なし`', '`次にすること`と`滞留理由`を空欄にする', '`レビュー回数`と`危険度`は残す', 'Statusは`Done`にする'),
        }
        self.assertEqual(set(rows), set(expected))
        for milestone, phrases in expected.items():
            for phrase in phrases:
                with self.subTest(milestone=milestone, phrase=phrase):
                    self.assertIn(phrase, rows[milestone])
        self.assertIn(
            '待ちが始まる節目では、`滞留理由`に待ちの理由と待ち始めた日付を書き、'
            '待ちが解消する節目では空欄に戻す',
            section,
        )

    def test_stale_detection_and_counting_principle(self):
        text = read('docs/03-project.md')
        for phrase in (
            '### 古い項目の検出',
            '`Done`で`待ち相手`が`なし`でない',
            '`In progress`で`次にすること`が空欄',
            '`レビュー回数`がレビュー記録の件数と合わない場合は、その場で記録に合わせて直す',
            '滞留の自動通知は行わない',
            '### 成果の数え方',
            '見取り図は、滞留と判断待ちを見つけ、人の出番を明らかにするために使う',
            '同意件数、必須指摘0件の回数、レビュー回数の少なさは、成果や担当者の評価として数えない',
            'レビュー回数が多い作業は、手戻りの兆候として工程の改善材料にする',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_field_provisioning_and_id_policy(self):
        text = read('docs/03-project.md')
        for phrase in (
            '### フィールドの用意',
            '初期化では5つのフィールドを作成し、既存Projectへは初期化・照合の手順で不足分を追加する',
            'field/option IDは設定へ保存せず、操作のたびにフィールド名と選択肢名で解決する',
            '同名フィールドの型が異なる場合は、上書き・削除・改名せず停止して確認する',
            '選択肢が不足する場合は、承認後に不足する選択肢だけを追加し、既存の選択肢は保持する',
            '未知の選択肢は削除せず、見取り図の値としては使わない',
            'フィールドが無いProjectでは、追加が済むまで進捗記録に5項目の現在値を書いて代替し、追加を案内する',
            '初期化でフィールド追加の承認が得られずフィールドがそろわない場合は、[初期化手順](../references/init.md)の終状態に従い、代替で初期化を完了扱いにしない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_init_creates_fields_and_adds_to_existing_projects(self):
        text = read('references/init.md')
        for phrase in (
            '進捗の見取り図フィールドの作成と読み戻しが対象ホストでできること',
            '進捗の見取り図の5フィールド',
            '`次にすること`＝テキスト',
            '`待ち相手`＝単一選択（`なし`／`実装担当`／`レビュー担当`／`承認者`／`外部依存`）',
            '`滞留理由`＝テキスト',
            '`レビュー回数`＝数値',
            '`危険度`＝単一選択（`高`／`中`／`低`）',
            'Project作成時も既存Projectの照合時も読み戻す',
            '不足するフィールドは変更計画に含め、承認後に作成する',
            '同名フィールドが既にある場合は、型と選択肢が正と一致すれば再利用する',
            '型が異なる場合や、選択肢が不足する場合は、上書き・削除・改名をせず停止して確認する',
'既存項目の5項目は自動で埋めず空欄のままにし、各作業の次の節目で更新する',
            '設定（`.agents/project.json`と`.agents/project.local.json`のいずれか）が保存されていない場合は、既存Projectがあっても新規初期化として扱う',
            '既存Projectの照合は、保存済みの設定がある場合に限る',
            '新規初期化では、見取り図フィールドがそろわないため設定自体を保存せず、初期化未完了として報告する',
            '既存Projectの照合では、既存の設定はそのまま保ち、見取り図フィールド未設定として報告し',
            '見取り図の5フィールド（名前・型・選択肢）',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_workflow_documents_reference_board_updates(self):
        expectations = {
            'docs/04-workflow.md': (
                '[進捗の見取り図](03-project.md#進捗の見取り図)',
                'Statusの遷移と同時に、見取り図の項目を節目の決まりに従って更新し、読み戻す',
                '完了時は見取り図の`待ち相手`を`なし`にし',
            ),
            'docs/02-issues.md': (
                '進捗記録の「次の作業」は、[進捗の見取り図](03-project.md#進捗の見取り図)の`次にすること`と一致させ',
                '見取り図のフィールドが無いProjectでは、進捗記録に5項目の現在値を書いて代替する',
            ),
            'docs/07-review.md': (
                '`レビュー回数`を記録済みの回数に合わせ',
                'レビュー依頼で明示する利用文脈は、見取り図の`危険度`の判定と一致させる',
            ),
            'SKILL.md': (
                '[進捗の見取り図](docs/03-project.md#進捗の見取り図)',
                '見取り図のレビュー回数・次にすること・待ち相手を更新してから指摘対応する',
                '登録時に見取り図の項目（危険度・次にすること・待ち相手・滞留理由）も節目の決まりに従って更新する',
                'Statusと見取り図の項目（次にすること・待ち相手）を同期する',
                '見取り図の待ち相手を「なし」にして次にすることと滞留理由を空欄にし',
            ),
        }
        for relative, phrases in expectations.items():
            text = read(relative)
            for phrase in phrases:
                with self.subTest(file=relative, phrase=phrase):
                    self.assertIn(phrase, text)


if __name__ == '__main__':
    unittest.main()
