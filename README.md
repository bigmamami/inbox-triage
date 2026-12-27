# 受信箱トリアージ / Inbox Triage with Human Approval

メールを分類（問い合わせ／請求／クレーム／営業／その他）し、緊急度を判定し、要約と返信下書きを作って、**人間承認キュー**（CSV＋Markdown）に出力するデモです。日本語・英語の混在に対応。Python標準ライブラリのみ、オフライン実行、APIキー不要。

> **自動送信はしません。** 全件 `status=pending` / `auto_send=false` で出力され、人間が確認・修正してから自分のメールクライアントで送信する設計です。
> **This tool never sends email.** Every draft waits in an approval queue for a human.

> サンプルメールはすべて架空です（送信者・内容とも実在しません。ドメインは `example.invalid`）。
> All sample messages are fictional.

## 実行方法 / Usage

```bash
cd inbox-triage
python3 main.py --input sample --out-dir output
python3 -m unittest discover -s tests -v
```

引数を省略すると `sample/` → `output/` で実行します。

## 入力 / Input

`.eml` 風テキストファイル（`.txt` / `.eml`）をディレクトリに置きます。

```text
From: someone@example.invalid
Subject: 商品の納期についてお問い合わせ
Date: 2026-12-28 09:12 JST

本文…
```

実運用では、メールボックスからのエクスポートや、受信をトリガーにした定期実行で同じ形式に落とし込む想定です（接続方法は環境に合わせて別途設計）。

## 出力 / Output

- `output/approval_queue.csv` — ファイル名、送信者、件名、日時、分類、緊急度、要約、返信下書き、承認ステータス
- `output/approval_queue.md` — 緊急度順に並べた確認用レポート（下書き付き）

実例は `output/` を参照してください。

## 仕組み / How it works

分類と緊急度判定はキーワードベースで、挙動が透明でテスト可能です。実案件ではこの部分をLLMによる分類・下書き生成に差し替えられますが、**人間承認ゲートはそのまま残す**のが本デモの設計方針です。誤送信・失礼な自動返信のリスクを構造的に避けます。

## カスタマイズ範囲 / Customization

- 分類カテゴリ・キーワード・緊急度ルールの調整（業種別の言い回し対応）
- 返信下書きテンプレートの差し替え（自社の文体・署名・定型文）
- 入力経路の接続（Gmail／Outlook等のエクスポート、共有メールボックスの定期取り込み）
- 出力先の変更（スプレッドシート、Slack／Chatwork等への通知は別途設計。送信は人間承認後）
- LLM分類・下書きへの差し替え（承認ゲート維持）

## English summary

Offline Python (stdlib only) demo that triages email text files in Japanese and English: classifies each message (inquiry / invoice / complaint / sales / other), estimates urgency, summarizes it, drafts a reply, and writes a human-approval queue as CSV + Markdown. It never sends email — every item is `status=pending`, `auto_send=false`. Run `python3 main.py` to process the fictional samples in `sample/`, and `python3 -m unittest discover -s tests -v` to run the tests.
