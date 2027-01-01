import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AIDE = ROOT / '.agents/skills/aide'


def read(relative):
    return (AIDE / relative).read_text(encoding='utf-8')


class RiskConfirmationContractTests(unittest.TestCase):
    def test_record_at_stop(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '### 実行リスク確認で止まった場合',
            '実行リスク確認や権限確認で作業が止まった場合は、確認を勝手に押し切らず、止まった時点で記録を残して依頼者へ確認する',
            '記録先は対象Issueのコメントとし、再開メモの形式に次を加える',
            '別担当が読めない作業メモだけに置かない',
            '止まった理由：確認の種類と、どの操作で止まったか',
            '未反映の決定：止まる前に決まったが、まだ反映していない決定',
            '再開位置：了承後に最初に行う一手と、対象Revision・ブランチ・作業場所',
            '了承が要る操作の範囲：進めると何が起きるか（対象と影響）と、進めない場合にどうなるか',
            '依頼者への確認文面には、止まった理由、済んだ範囲と残り、進めると何が起きるか、進めない場合の扱いを含め',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_resume_and_no_approval(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '了承が得られたら、承認記録の定型（何を：実行リスク確認の了承）で、対象Issueコメントへ記録してから再開する',
            '代表Issueへ記録する場合は、代表Issue自身の見取り図を別作業の再開位置で上書きせず、見取り図の更新は対象Issueがある場合だけに行う',
            '対象Issueが無く代表Issueがある場合は代表Issueコメントへ、どちらも無い場合は引き継ぎ報告へ承認記録を追記し',
            '対象Issueが無く代表Issueがある場合は代表Issueコメントへ、どちらも無い場合は引き継ぎ報告へ、中止の理由と判断を追記して作業を閉じる',
            '再開時に記録と実状態（Repositoryのremote、作業ツリー、Issue・PR・Projectの状態）を照合してから進める',
            '了承の範囲を超える操作は行わず、範囲外の操作が必要になった場合は改めて確認する',
            '同じ確認が繰り返し出る場合は、記録した了承の範囲内では再確認せず、範囲が変わる場合だけ改めて確認する',
            '確認を省略したり自動で了承したりする仕組みは作らない',
            '了承が得られなかった場合は、その操作を行わず、了承なしでできる範囲で作業を閉じるか、中断として再開メモを残す',
            '進めるか止めるかの判断自体が得られない間は、対象Issueがある場合は待ち相手を`承認者`のままにし、勝手に再開しない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


    def test_approval_record_classification(self):
        text = read('docs/04-workflow.md')
        for phrase in (
            '実行リスク確認や権限確認で止まった操作の了承も承認の対象にする',
            '- 何を：<着手／推奨実施／マージ／リリース／例外判断／実行リスク確認の了承>',
            '| 実行リスク確認の了承 | 止まった操作と、その対象を特定する識別子',
            '対象Issueコメント。対象Issueが無く代表Issueがある場合は代表Issueコメント、どちらも無い場合は引き継ぎ報告',
            '対象Issueも代表Issueも無く引き継ぎ報告へ記録する場合は、その記録が残るまで承認済みとして扱わない',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == '__main__':
    unittest.main()
