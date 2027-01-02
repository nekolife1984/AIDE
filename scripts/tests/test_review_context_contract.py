import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ReviewContextContractTests(unittest.TestCase):
    def test_context_and_rejection_are_part_of_review_rules(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '想定ユーザー', '動作環境', 'データの性質', '個人・ローカル限定',
            '不特定多数・外部アクセスあり', '原則として必須にしない',
            '責任者の最終判断', '文脈が変わった場合', '再評価',
            '単に対応コストが高いだけでは拒否しない', '推測で安全と決めつけない',
            '過剰と判断した理由／判断者・合意／状態：採用せず',
            '前提条件の現実味', '意図的に作らないと起きないか', '強い権限や特殊な状態',
            '影響の可逆性', '履歴・バックアップ・再生成', '不可逆な影響は厳格に見る',
            '既存の緩和策', '他の層で既に止まっているか', '単体の弱さだけで実害と判断しない',
            '個人情報・認証情報・金銭に関するデータや法規制が絡む事項',
            'データの性質を必ず明示する', '個人・ローカル限定でも水準を下げない',
            '試作から本番への移行も文脈の変更として扱う',
            'この下限は、以下の緩和の目安より優先する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertEqual(text.count('- 利用文脈：想定ユーザー'), 2)

    def test_required_findings_consider_context_and_impact(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '必須かどうかは、利用文脈に照らして総合的に判断する',
            '通常利用で起こるか、どの契約が破られるか、実際の影響、代替経路の有無、回復可能性',
            '表示不具合にも同じ基準を適用し、一律に提案としない',
            '必要な項目が表示されず、利用者が確認済みと誤認して先に進むおそれがある場合は必須になり得る',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_initial_review_includes_invariants_and_combination_table(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '初回レビューの依頼には、受け入れ条件・差分・利用文脈に加えて次の2点を添える',
            '今回守る不変条件：変更後も成立すべき条件',
            '組み合わせ表：入力や状態の組み合わせと期待結果',
            '小さな変更で該当しない項目は、その旨を明示すれば省略できる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_re_review_covers_the_full_diff_and_three_priorities(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '指摘対応で差分が変わった場合は、過去のレビュー結果を流用せず、変更後の最終差分全体を再レビューする',
            '次の3点を重点的に確認する',
            '前回の指摘が解消されたか',
            '修正が共通処理の利用箇所にどう影響するか',
            '合意した不変条件が維持されているか',
            '重点外でも、正しさ・安全性を損なう問題を見つけたら指摘できる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_repeated_mandatory_fixes_offer_root_cause_consultation(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '同じ領域で必須指摘が2回以上続けて出る',
            '修正のたびに新しい組み合わせで必須指摘が出る',
            '判定や集計が複数箇所に散っている疑いがある',
            '個別修正の継続や打ち切りと並べて、上位モデルへ根本原因と根本解決を聞く選択肢を必ず提示する',
            '特定のモデル名やサービス名を文書に固定しない',
            '兆候が無い通常の必須修正では、毎回この相談を挟まない',
            '上位モデルが利用上限などで使えない場合は、相談文をファイルに残し、回復後に再試行するか個別修正へ戻るかを選べる形にする',
            '代替モデルへ勝手に切り替えない',
            '相談で得た根本対策を実施する場合は、対策の範囲と優先順を依頼者または承認者に示して確認を取ってから実施する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_recommendation_confirmation_waits_for_zero_mandatory(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '推奨指摘の採否確認は、必須指摘の修正と再レビューを先に終え、必須0件になってから',
            'その時点でたまっている推奨指摘をまとめて行う',
            '推奨指摘が出るたびに確認を挟まない',
            '各推奨指摘に実施／見送りの判断とその理由を添える',
            '通常利用で起こるか、影響の大きさ、修正の負担',
            '判断と理由の提示は採否の材料であり、作者の判断や承認の代わりにはしない',
            '提案（推奨指摘）の採否は作者が判断するのが原則',
            '新規推奨指摘は記録して後回しにし、必須指摘が0件ならマージまで進める',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_unimplemented_recommendations_are_disposed_before_closing(self):
        text = (ROOT / '.agents/skills/aide/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '推奨指摘を未実施で閉じるときは、後続Issue化するか見送るかを決めてから閉じる',
            '決めずにレビュー記録だけへ残して閉じない',
            '後続Issue化する場合は、推奨指摘の内容、実施寄りか見送り寄りかの判断、その理由を後続Issueの本文へ書き、Projectの`Backlog`へ登録して、元のIssueへ後続Issueの番号を記録する',
            '見送る場合は、再提案しないものとして、見送りの理由を元のIssueのレビュー記録または完了記録へ残す',
            'いずれの場合も、件数だけを書かず、中身の一覧や内訳を書く',
            '実施寄りの推奨指摘を後続Issue化せず見送る場合は、その理由を明記する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_workflow_transmits_context_and_tracks_rejection(self):
        text = (ROOT / '.agents/skills/aide/SKILL.md').read_text(encoding='utf-8')
        for phrase in (
            '想定ユーザー・動作環境', '結果と利用文脈', '過剰な必須指摘の不採用', '文脈変更時に再評価',
            '個人情報等を扱う変更でのデータの性質の明示は[レビュールール](docs/07-review.md#利用文脈)に従い必須',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
