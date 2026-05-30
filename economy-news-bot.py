import json
import urllib.request
import urllib.parse
import boto3

def get_secret(name):
    client = boto3.client("secretsmanager")
    secret = client.get_secret_value(SecretId=name)["SecretString"]
    return json.loads(secret)

def translate(text):
    params = urllib.parse.urlencode({
        "client": "gtx",
        "sl": "auto",
        "tl": "ja",
        "dt": "t",
        "q": text
    })
    url = f"https://translate.googleapis.com/translate_a/single?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as res:
        return json.loads(res.read())[0][0][0]

KEYWORDS = [
    "interest rate", "inflation", "fed", "federal reserve",
    "boj", "bank of japan",
    "stock", "market", "nasdaq", "dow",
    "earnings", "forecast", "revenue",
    "gdp", "economy"
]

def score_article(title):
    score = 0
    title_lower = title.lower()
    for kw in KEYWORDS:
        if kw in title_lower:
            score += 1
    return score

def get_news(query, api_key):
    params = urllib.parse.urlencode({
        "q": query,
        "sortBy": "publishedAt",
        "language": "en",
        "apiKey": api_key,
        "pageSize": 20
    })
    url = f"https://newsapi.org/v2/everything?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as res:
        articles = json.loads(res.read()).get("articles", [])

    scored = []
    for article in articles:
        title = article["title"]
        s = score_article(title)
        if s > 0:
            scored.append((s, title))

    scored.sort(reverse=True, key=lambda x: x[0])

    result = []
    for s, title in scored[:5]:
        jp = translate(title)
        result.append(f"- {jp}")

    return "\n".join(result) if result else "重要ニュースなし"

def lambda_handler(event, context):
    newsapi_key = get_secret("news-bot/newsapi-key")["key"]
    webhook_url = get_secret("news-bot/discord-webhook")["url"]

    jp_news = get_news("Japan economy OR Japan stock", newsapi_key)
    us_news = get_news("US economy OR US stock market", newsapi_key)

    message = f"""📰 今日の重要ニュース

🇯🇵 日本
{jp_news}

🇺🇸 アメリカ
{us_news}"""

    payload = json.dumps({"content": message}).encode()
    req = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "DiscordBot (https://github.com/your-bot, 1.0)"
        },
        method="POST",
    )
    urllib.request.urlopen(req)
    return {"statusCode": 200}