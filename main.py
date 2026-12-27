#!/usr/bin/env python3
"""Inbox triage demo: classify, prioritize, summarize, draft replies.

Reads .eml-style text files (headers + blank line + body), classifies each
message (inquiry / invoice / complaint / sales / other), estimates urgency,
extracts a short summary, generates a reply draft, and writes a
human-approval queue as CSV + Markdown.

Safety design: this tool NEVER sends email. Every draft is written to the
approval queue with status "pending" and auto_send=false. A human reviews,
edits, and sends from their own mail client.

Standard library only, fully offline, no API keys. Classification is
keyword-based so the behavior is transparent and testable; in a real
deployment the classifier/drafter can be swapped for an LLM step while
keeping the same approval gate.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

CATEGORIES = {
    "complaint": {
        "label_ja": "クレーム", "label_en": "Complaint",
        "keywords": ["クレーム", "返金", "不良", "壊れ", "苦情", "不満", "解約したい",
                     "complaint", "refund", "broken", "damaged", "unacceptable", "cancel my"],
    },
    "invoice": {
        "label_ja": "請求", "label_en": "Invoice / billing",
        "keywords": ["請求書", "請求", "支払い", "振込", "領収書", "見積書の金額",
                     "invoice", "billing", "payment due", "receipt", "amount due"],
    },
    "sales": {
        "label_ja": "営業", "label_en": "Sales pitch",
        "keywords": ["ご提案", "営業", "導入事例", "無料トライアル", "資料送付", "セミナー",
                     "partnership", "book a demo", "free trial", "our platform", "webinar"],
    },
    "inquiry": {
        "label_ja": "問い合わせ", "label_en": "Inquiry",
        "keywords": ["問い合わせ", "お問い合わせ", "質問", "教えて", "見積もり", "見積",
                     "在庫", "納期", "question", "inquiry", "quote", "how much",
                     "do you offer", "availability"],
    },
}

URGENT_KEYWORDS = ["至急", "緊急", "本日中", "期限", "障害", "止まって", "返金",
                   "urgent", "asap", "immediately", "deadline", "outage", "refund"]
SOON_KEYWORDS = ["今週中", "お早め", "確認をお願い", "reminder", "follow up",
                 "following up", "this week"]


def parse_message(text: str) -> dict:
    """Parse an .eml-style text: headers, blank line, body."""
    head, _, body = text.partition("\n\n")
    headers: dict[str, str] = {}
    last_key = None
    for line in head.splitlines():
        if line[:1] in (" ", "\t") and last_key:  # folded header
            headers[last_key] += " " + line.strip()
            continue
        if ":" in line:
            key, value = line.split(":", 1)
            last_key = key.strip().lower()
            headers[last_key] = value.strip()
    return {
        "from": headers.get("from", ""),
        "subject": headers.get("subject", "(件名なし)"),
        "date": headers.get("date", ""),
        "body": body.strip(),
    }


def is_japanese(text: str) -> bool:
    return bool(re.search(r"[ぁ-んァ-ヶ一-龠]", text))


def classify(subject: str, body: str) -> str:
    """Keyword scoring. Complaint/invoice win ties (checked first)."""
    text = f"{subject}\n{body}".lower()
    best, best_score = "other", 0
    for category, spec in CATEGORIES.items():
        score = sum(2 if kw.lower() in subject.lower() else 1
                    for kw in spec["keywords"] if kw.lower() in text)
        if score > best_score:
            best, best_score = category, score
    return best


def urgency(subject: str, body: str, category: str) -> str:
    text = f"{subject}\n{body}".lower()
    if any(kw.lower() in text for kw in URGENT_KEYWORDS):
        return "high"
    if category == "complaint":
        return "high"
    if any(kw.lower() in text for kw in SOON_KEYWORDS) or category == "invoice":
        return "medium"
    return "low"


def summarize(body: str, limit: int = 120) -> str:
    """First meaningful lines, whitespace-collapsed, truncated."""
    lines = [ln.strip() for ln in body.splitlines()
             if ln.strip() and not ln.strip().startswith((">", "--", "※"))]
    text = " ".join(lines)
    text = re.sub(r"\s+", " ", text)
    return text[:limit] + ("…" if len(text) > limit else "")


DRAFTS = {
    "inquiry": {
        "ja": "お問い合わせありがとうございます。内容を確認のうえ、担当より改めてご連絡いたします。お急ぎの場合は本メールへご返信ください。",
        "en": "Thank you for your inquiry. We have received your message and will get back to you shortly. If it is urgent, please reply to this email.",
    },
    "invoice": {
        "ja": "請求に関するご連絡ありがとうございます。金額と期日を確認し、担当よりご連絡いたします。請求書番号がお分かりでしたらお知らせください。",
        "en": "Thank you for your message about billing. We will verify the amount and due date and follow up. Please share the invoice number if available.",
    },
    "complaint": {
        "ja": "このたびはご迷惑をおかけし、誠に申し訳ございません。状況を確認し、担当より優先してご連絡いたします。差し支えなければ、発生日時と症状を教えてください。",
        "en": "We sincerely apologize for the inconvenience. We are looking into this as a priority and will contact you shortly. Could you share when the issue occurred and what happened?",
    },
    "sales": {
        "ja": "ご提案ありがとうございます。内容を確認し、関心がある場合にこちらからご連絡いたします。",
        "en": "Thank you for your proposal. We will review it and reach out if there is a fit.",
    },
    "other": {
        "ja": "ご連絡ありがとうございます。内容を確認のうえ、必要に応じてご連絡いたします。",
        "en": "Thank you for your message. We will review it and follow up if needed.",
    },
}


def draft_reply(category: str, subject: str, body: str) -> str:
    lang = "ja" if is_japanese(f"{subject} {body}") else "en"
    greeting = "ご担当者様\n\n" if lang == "ja" else "Hello,\n\n"
    closing = "\n\nよろしくお願いいたします。" if lang == "ja" else "\n\nBest regards"
    return greeting + DRAFTS[category][lang] + closing


def triage_file(path: Path) -> dict:
    message = parse_message(path.read_text(encoding="utf-8"))
    category = classify(message["subject"], message["body"])
    return {
        "file": path.name,
        "from": message["from"],
        "subject": message["subject"],
        "date": message["date"],
        "category": category,
        "category_ja": CATEGORIES.get(category, {"label_ja": "その他"})["label_ja"],
        "urgency": urgency(message["subject"], message["body"], category),
        "summary": summarize(message["body"]),
        "draft": draft_reply(category, message["subject"], message["body"]),
        "status": "pending",
        "auto_send": False,
    }


URGENCY_ORDER = {"high": 0, "medium": 1, "low": 2}


def triage_dir(input_dir: str | Path) -> list[dict]:
    files = sorted(Path(input_dir).glob("*.txt")) + sorted(Path(input_dir).glob("*.eml"))
    rows = [triage_file(f) for f in files]
    rows.sort(key=lambda r: (URGENCY_ORDER[r["urgency"]], r["file"]))
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    fields = ["file", "from", "subject", "date", "category", "category_ja",
              "urgency", "summary", "draft", "status", "auto_send"]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "auto_send": str(row["auto_send"]).lower()})


def render_markdown(rows: list[dict]) -> str:
    lines = [
        "# 受信箱トリアージ承認キュー / Inbox Triage Approval Queue",
        "",
        "- 本ツールは自動送信しません。全件 `status=pending` / `auto_send=false` で、"
        "人間が確認・修正してから自分のメールクライアントで送信します。",
        "- This tool never sends email. A human approves every draft first.",
        "- サンプルメールはすべて架空です。/ All sample messages are fictional.",
        "",
        f"全{len(rows)}件（緊急度順）",
        "",
    ]
    for row in rows:
        lines += [
            f"## [{row['urgency']}] {row['subject']}",
            "",
            f"- ファイル: {row['file']} / From: {row['from']} / Date: {row['date']}",
            f"- 分類: {row['category_ja']} ({row['category']}) / 緊急度: {row['urgency']}",
            f"- 要約: {row['summary']}",
            "- 返信下書き（要承認）:",
            "",
            "```text",
            row["draft"],
            "```",
            "",
        ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="受信箱トリアージ（分類・緊急度・要約・返信下書き、自動送信なし）")
    parser.add_argument("--input", default="sample", help="メールサンプル（.txt/.eml）ディレクトリ")
    parser.add_argument("--out-dir", default="output", help="出力ディレクトリ")
    args = parser.parse_args(argv)

    rows = triage_dir(args.input)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(rows, out_dir / "approval_queue.csv")
    (out_dir / "approval_queue.md").write_text(render_markdown(rows), encoding="utf-8")
    counts = {u: sum(1 for r in rows if r["urgency"] == u) for u in URGENCY_ORDER}
    print(f"triaged {len(rows)} messages "
          f"(high={counts['high']}, medium={counts['medium']}, low={counts['low']}); "
          f"wrote {out_dir / 'approval_queue.csv'} and {out_dir / 'approval_queue.md'}; "
          f"auto_send=false for all")
    return 0


if __name__ == "__main__":
    sys.exit(main())
