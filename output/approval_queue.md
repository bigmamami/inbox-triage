# 受信箱トリアージ承認キュー / Inbox Triage Approval Queue

- 本ツールは自動送信しません。全件 `status=pending` / `auto_send=false` で、人間が確認・修正してから自分のメールクライアントで送信します。
- This tool never sends email. A human approves every draft first.
- サンプルメールはすべて架空です。/ All sample messages are fictional.

全6件（緊急度順）

## [high] 至急：届いた商品が壊れていました。返金をお願いします

- ファイル: 03_complaint_ja.txt / From: sato-customer@example.invalid / Date: 2026-12-28 11:47 JST
- 分類: クレーム (complaint) / 緊急度: high
- 要約: ご担当者様 架空サンプルです。本日届いた商品を開封したところ、部品が壊れていました。 仕事で使う予定だったため、至急対応をお願いします。返金か交換か、どちらになるか教えてください。
- 返信下書き（要承認）:

```text
ご担当者様

このたびはご迷惑をおかけし、誠に申し訳ございません。状況を確認し、担当より優先してご連絡いたします。差し支えなければ、発生日時と症状を教えてください。

よろしくお願いいたします。
```

## [medium] 12月分請求書の送付と支払い期日の確認

- ファイル: 02_invoice_ja.txt / From: accounting@example.invalid / Date: 2026-12-28 10:03 JST
- 分類: 請求 (invoice) / 緊急度: medium
- 要約: ご担当者様 架空サンプルです。12月分の請求書を添付いたします。 支払い期日は来月末日です。振込先に変更はありません。 領収書が必要な場合はお知らせください。
- 返信下書き（要承認）:

```text
ご担当者様

請求に関するご連絡ありがとうございます。金額と期日を確認し、担当よりご連絡いたします。請求書番号がお分かりでしたらお知らせください。

よろしくお願いいたします。
```

## [medium] Partnership proposal: book a demo of our platform

- ファイル: 04_sales_en.txt / From: outreach@example.invalid / Date: 2026-12-28 08:20 JST
- 分類: 営業 (sales) / 緊急度: medium
- 要約: Hello, This is a fictional sample. Our platform helps teams automate reporting. Would you like to book a demo or start a…
- 返信下書き（要承認）:

```text
Hello,

Thank you for your proposal. We will review it and reach out if there is a fit.

Best regards
```

## [low] 商品の納期についてお問い合わせ

- ファイル: 01_inquiry_ja.txt / From: tanaka@example.invalid / Date: 2026-12-28 09:12 JST
- 分類: 問い合わせ (inquiry) / 緊急度: low
- 要約: ご担当者様 架空サンプルです。御社サイトで拝見した商品について、在庫と納期を教えてください。 来月上旬に10個ほど必要になる見込みです。見積もりもあわせてお願いできますか。 よろしくお願いいたします。
- 返信下書き（要承認）:

```text
ご担当者様

お問い合わせありがとうございます。内容を確認のうえ、担当より改めてご連絡いたします。お急ぎの場合は本メールへご返信ください。

よろしくお願いいたします。
```

## [low] Question about pricing and availability

- ファイル: 05_inquiry_en.txt / From: jane@example.invalid / Date: 2026-12-28 13:05 JST
- 分類: 問い合わせ (inquiry) / 緊急度: low
- 要約: Hello, This is a fictional sample. Could you send me a quote for 50 units? How much would shipping cost, and do you offe…
- 返信下書き（要承認）:

```text
Hello,

Thank you for your inquiry. We have received your message and will get back to you shortly. If it is urgent, please reply to this email.

Best regards
```

## [low] 年末年始の休業期間のお知らせ

- ファイル: 06_other_ja.txt / From: newsletter@example.invalid / Date: 2026-12-28 07:00 JST
- 分類: その他 (other) / 緊急度: low
- 要約: 架空サンプルです。年末年始は12月30日から1月3日まで休業いたします。 期間中にいただいたご連絡は、1月4日以降に順次対応いたします。
- 返信下書き（要承認）:

```text
ご担当者様

ご連絡ありがとうございます。内容を確認のうえ、必要に応じてご連絡いたします。

よろしくお願いいたします。
```
