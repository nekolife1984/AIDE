import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AIDE = ROOT / '.agents/skills/aide'


def read(relative):
    return (AIDE / relative).read_text(encoding='utf-8')


class ProgressVisibilityContractTests(unittest.TestCase):
    def test_progress_format_and_milestones(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '### 長い作業の進捗の見せ方',
            '進捗は件数と工程名の両方で示し、完了件数、着手中、残りが一目で分かる形にする',
            '進捗：完了 <完了件数>/<全体件数>、着手中 <工程名またはIssue番号>、残り <残件数>（<残りの対象>）',
            '件数の単位は、Issue数か工程数かをそろえて示し、着手中と残りの括弧の中身も同じ単位で書く',
            '「残り」は着手中を含まない未着手分とし、完了件数、着手中件数、残りの合計が全体件数と合う形にする',
            '並列実行で着手中が複数ある場合は、着手中の件数と対象をすべて示す',
            '全体件数が定まらない作業では、完了した工程、着手中の工程、残りの工程を工程名で示す',
            '進捗を出す節目は、工程の切り替わり（設計確定、実装完了、レビュー記録、PR作成、マージなど）と、同じ工程が長く続く場合の時間の両面で決める',
            '停滞確認の間隔そのものは固定せず、作業の規模に合わせる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_stale_display_and_quiet_line(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '実行環境の表示文言（実行中表示や工程名の表示など）が古いまま残り、実際の工程と食い違う場合は、実状態を正として報告する',
            '表示文言だけを根拠に停滞と断定せず、Issue・PR・作業ツリー・最終更新などの実状態を確認してから',
            '進捗がある間は、節目以外では静かにし、逐次ログで依頼者を煩わせない',
            '最後の動きが目安の間隔を超えて確認できない場合は、依頼者に聞かれる前に先回りして、済んだ範囲、止まっている位置、次の一手を報告する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == '__main__':
    unittest.main()
