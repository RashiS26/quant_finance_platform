from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from newsapi import NewsApiClient
from config import NEWS_API_KEY

analyzer = SentimentIntensityAnalyzer()
newsapi  = NewsApiClient(api_key=NEWS_API_KEY)

def get_news_sentiment(query: str, num_articles: int = 20) -> list[dict]:
    articles = newsapi.get_everything(q=query, language="en",
                                      sort_by="publishedAt",
                                      page_size=num_articles)["articles"]
    results = []
    for a in articles:
        text   = f"{a['title']}. {a.get('description','')}"
        scores = analyzer.polarity_scores(text)
        results.append({
            "title":      a["title"],
            "published":  a["publishedAt"],
            "url":        a["url"],
            "compound":   scores["compound"],
            "sentiment":  "positive" if scores["compound"] > 0.05
                          else "negative" if scores["compound"] < -0.05
                          else "neutral"
        })
    return results