# Economy News Bot

日本・米国の経済ニュースを自動収集し、重要度の高い記事を日本語に翻訳してDiscordに通知するAWS Lambda関数です。

## 処理の流れ

1. [NewsAPI](https://newsapi.org/) から「日本の経済・株式」「米国の経済・株式」に関する記事をそれぞれ最大20件取得
2. 記事タイトルに `interest rate` `inflation` `fed` `boj` `stock` `market` `gdp` などの経済キーワードが含まれるかでスコアリングし、上位5件を抽出
3. Google翻訳の非公式エンドポイントを使って記事タイトルを日本語に翻訳
4. 日本・米国それぞれのニュースをまとめて、Discord Webhook にメッセージとして投稿

## 特徴

- 外部ライブラリ非依存（`urllib` の標準ライブラリのみでHTTPリクエストを実装）
- APIキーやWebhook URLはコードに直書きせず、AWS Secrets Manager から取得

## 必要な環境・シークレット

AWS Lambda上での実行を想定しており、以下をAWS Secrets Managerに登録しておく必要があります。

| シークレット名 | 内容 |
|---|---|
| `news-bot/newsapi-key` | `{"key": "NewsAPIのAPIキー"}` |
| `news-bot/discord-webhook` | `{"url": "DiscordのWebhook URL"}` |

## 技術構成

- Python 3
- `boto3`（AWS Secrets Manager アクセス）
- NewsAPI（ニュース取得）
- Google翻訳（非公式エンドポイント、翻訳）
- Discord Webhook（通知）

## デプロイ

`economy-news-bot.py` の `lambda_handler` をエントリーポイントとして、AWS Lambda にデプロイしてください（`boto3` はLambda実行環境に標準で含まれています）。EventBridge等でスケジュール実行することで、毎日定時に通知させることができます。
