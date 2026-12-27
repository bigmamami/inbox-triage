import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import main as it  # noqa: E402

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample"


class TestParse(unittest.TestCase):
    def test_headers_and_body(self):
        msg = it.parse_message(
            "From: a@example.invalid\nSubject: テスト\nDate: 2026-12-28\n\n本文です。\n2行目。")
        self.assertEqual(msg["from"], "a@example.invalid")
        self.assertEqual(msg["subject"], "テスト")
        self.assertIn("本文です", msg["body"])

    def test_folded_header(self):
        msg = it.parse_message("Subject: long\n subject line\n\nbody")
        self.assertEqual(msg["subject"], "long subject line")


class TestClassify(unittest.TestCase):
    def test_categories_ja_en(self):
        cases = [
            ("納期のお問い合わせ", "在庫を教えてください", "inquiry"),
            ("12月分請求書", "支払い期日の確認です", "invoice"),
            ("商品が壊れていました", "返金をお願いします", "complaint"),
            ("ご提案", "無料トライアルのご案内です", "sales"),
            ("Partnership proposal", "book a demo of our platform", "sales"),
            ("Question about pricing", "could you send a quote?", "inquiry"),
            ("年末年始のお知らせ", "休業いたします", "other"),
        ]
        for subject, body, expected in cases:
            with self.subTest(subject=subject):
                self.assertEqual(it.classify(subject, body), expected)

    def test_urgency(self):
        self.assertEqual(it.urgency("至急", "本日中に対応を", "inquiry"), "high")
        self.assertEqual(it.urgency("壊れていました", "返金希望", "complaint"), "high")
        self.assertEqual(it.urgency("請求書", "ご確認ください", "invoice"), "medium")
        self.assertEqual(it.urgency("お知らせ", "休業します", "other"), "low")


class TestDraftAndSummary(unittest.TestCase):
    def test_draft_language(self):
        self.assertIn("ありがとうございます", it.draft_reply("inquiry", "質問", "教えてください"))
        self.assertIn("Thank you", it.draft_reply("inquiry", "Question", "please help"))

    def test_summary_truncates(self):
        summary = it.summarize("あ" * 300)
        self.assertLessEqual(len(summary), 121)
        self.assertTrue(summary.endswith("…"))


class TestEndToEnd(unittest.TestCase):
    def test_sample_dir(self):
        rows = it.triage_dir(SAMPLE_DIR)
        self.assertEqual(len(rows), 6)
        by_file = {r["file"]: r for r in rows}
        self.assertEqual(by_file["01_inquiry_ja.txt"]["category"], "inquiry")
        self.assertEqual(by_file["02_invoice_ja.txt"]["category"], "invoice")
        self.assertEqual(by_file["03_complaint_ja.txt"]["category"], "complaint")
        self.assertEqual(by_file["03_complaint_ja.txt"]["urgency"], "high")
        self.assertEqual(by_file["04_sales_en.txt"]["category"], "sales")
        self.assertEqual(by_file["05_inquiry_en.txt"]["category"], "inquiry")
        self.assertEqual(by_file["06_other_ja.txt"]["category"], "other")
        # Safety invariant: nothing is ever auto-sent.
        self.assertTrue(all(r["status"] == "pending" and r["auto_send"] is False for r in rows))
        # Sorted by urgency: high first.
        self.assertEqual(rows[0]["urgency"], "high")

    def test_cli_writes_queue_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = it.main(["--input", str(SAMPLE_DIR), "--out-dir", tmp])
            self.assertEqual(rc, 0)
            csv_path = Path(tmp) / "approval_queue.csv"
            md_path = Path(tmp) / "approval_queue.md"
            with csv_path.open(encoding="utf-8") as fh:
                records = list(csv.DictReader(fh))
            self.assertEqual(len(records), 6)
            self.assertTrue(all(r["auto_send"] == "false" for r in records))
            md = md_path.read_text(encoding="utf-8")
            self.assertIn("自動送信しません", md)
            self.assertIn("架空", md)


if __name__ == "__main__":
    unittest.main()
