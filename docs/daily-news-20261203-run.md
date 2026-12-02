## 2026-12-03 Codex CLI 0.173.0更新（公開工程中）

- 公式CLI 0.173.0のプレビュー追随・画像添付保持・MCP接続共有・実行前フックの失敗時停止を保存編集JSONから更新。初回日付/OGPを保持し、0.172.0を履歴へ1回追加。
- 公開ニュース10月13日版4件とブログ内入口は維持。12月3日候補5件はoutputs/daily-20261203に保存のみ、方針回答待ち。
- 最新統合679b7488と本番38URL/793資産を照合して新baselineに採用。更新前再生成差分0、最終4資産変更・789保持。ArtCraft2記事/画像9点byte一致。Python52試験・Node11試験・assets検証成功。Worker変更なし。
- 最上位モデルの新イベントなし、my-update再実行なし。実機cacheの取得日時が無効のため提供確認はpending、完了基準は保持。
- 統合SHAからの再生成・公開ガード・配備・本番操作確認を今回工程記録で追跡。追加診断QAは全項目の実操作が終わるまで未完了。

公式: https://github.com/openai/codex/releases/tag/rust-v0.173.0
https://learn.chatgpt.com/docs/whats-new.md

調査開始時の本番版96c0a93a。最新793資産を.daily-baseline-20261203/publicへ保存。次回も直前正常公開版を照合し、今回の古いbaselineを固定で使わない。SNS/GBP/メール/課金/認証/DNS変更なし。
