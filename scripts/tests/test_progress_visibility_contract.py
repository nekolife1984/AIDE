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

    def test_proactive_report_owner_and_stall_line(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '進捗報告と先回り報告の担い手は、作業の形で分ける',
            '作業者が動いている間は、作業者本人が節目の進捗報告と、表示文言と実状態が食い違う場合の報告を出す',
            '作業を委任している場合は、委任側・見守る側が最後の動きと実状態を確認し、作業者自身が止まって報告できない場合に先回り報告を出す',
            '委任側・見守る側が居ない単独作業では、作業者自身が止まると先回り報告を出せないため、依頼時に報告の担い手と確認の間隔を合意しておく',
            '合意が無い単独作業では、先回り報告は出せない前提とし、節目の進捗報告と中断時の再開メモで状態を残す',
            '停滞そのものは関所停止ではなく、まず先回り報告の対象とする',
            '関所で止める条件に当たる場合（承認待ち、必須指摘が残り修正と再レビューの上限に達した場合、実行リスク確認、セキュリティ通知など）は、報告に加えて',
            '関所で止める条件に当たらない場合は、済んだ範囲、止まっている位置、次の一手を報告し、再開指示や確認の判断を依頼者へ仰ぐところまでを先回り報告の範囲とする',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_completion_report_is_required_and_missing_report_uses_live_state(self):
        text = read('docs/02-issues.md')
        for phrase in (
            '作業の完了報告は必須とし、作業が終わったら済んだ範囲、検証結果、残りを依頼者へ報告する',
            '完了報告が返らない場合は、報告を待ち続けるだけでなく、実状態を確認して完了かどうかを判断する',
            '確認する実状態は、Issueの状態と完了条件のチェック、PRの作成・マージ状態、作業ツリーとブランチの状態、テストとCIの結果、ProjectのStatusと見取り図の項目である',
            '実状態から完了の根拠（マージ済み、完了条件の確認、検証とCIの成功、IssueとProjectの完了状態）がそろう場合は、完了として扱い、確認した実状態を根拠に報告し直し、不足している完了記録を補う',
            '完了済みの作業を再実行しない',
            '実状態から完了が確認できない場合は、推測で完了と扱わず、済んだ範囲と残りを分けて報告し、止まっている位置と次の一手を示す',
            '記録と実状態が食い違う場合は、実状態を正として記録を更新してから判断する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == '__main__':
    unittest.main()
