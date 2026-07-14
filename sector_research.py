# -*- coding: utf-8 -*-

import os
from groq import Groq

GROQ_API_KEY = os.environ["GROQ_API_KEY"]

client = Groq(api_key=GROQ_API_KEY)

PORTFOLIO_HOLDINGS = {
    "TOP_PRIORITY": {
        "NVIDIA": ["NVDA", "nvidia"],
        "Apple": ["AAPL", "apple"],
        "Alphabet": ["GOOGL", "alphabet", "google"],
        "Microsoft": ["MSFT", "microsoft"],
        "Altria": ["MO", "altria"]
    },
    "HIGH_PRIORITY": {
        "AbbVie": ["ABBV", "abbvie"],
        "Bank of America": ["BAC", "bank of america"],
        "Meta": ["META", "meta", "facebook"],
        "Cisco": ["CSCO", "cisco"],
        "Lam Research": ["LRCX", "lam research"],
        "Chevron": ["CVX", "chevron"],
        "EOG Resources": ["EOG", "eog resources"],
        "JPMorgan Chase": ["JPM", "jpmorgan chase"],
        "Aflac": ["AFL", "aflac"],
        "Kroger": ["KR", "kroger"],
        "Garmin": ["GRMN", "garmin"],
        "Spire": ["SR", "spire"]
    },
    "MEDIUM_PRIORITY": {
        "Amazon": ["AMZN", "amazon"],
        "ADP": ["ADP", "adp"],
        "Booz Allen": ["BAH", "booz allen"],
        "Broadcom": ["AVGO", "broadcom"],
        "Citigroup": ["C", "citigroup"],
        "Comcast": ["CMCSA", "comcast"],
        "Dollar General": ["DG", "dollar general"],
        "EQT": ["EQT", "eqt"],
        "Federal Ag Mortgage": ["AGM", "federal ag mortgage"],
        "Flowserve": ["FLS", "flowserve"],
        "GE Vernova": ["GEV", "ge vernova"],
        "Gilead": ["GILD", "gilead"],
        "IBM": ["IBM", "ibm"],
        "Mastercard": ["MA", "mastercard"],
        "Merck": ["MRK", "merck"],
        "Qualcomm": ["QCOM", "qualcomm"],
        "Pfizer": ["PFE", "pfizer"],
        "Lockheed Martin": ["LMT", "lockheed martin"],
        "Cummins": ["CMI", "cummins"],
        "Devon Energy": ["DVN", "devon energy"],
        "Lowe’s": ["LOW", "lowe's"],
        "Steel Dynamics": ["STLD", "steel dynamics"],
        "UGI": ["UGI", "ugi"],
        "W.P. Carey": ["WPC", "w.p. carey"],
        "Wells Fargo": ["WFC", "wells fargo"],
        "Unum": ["UNM", "unum"]
    }
}

SECTOR_KEYWORDS = {
    "Tech": ["tech", "technology", "semiconductor", "software", "hardware", "AI", "artificial intelligence", "cloud computing", "data center"],
    "Financials": ["financials", "bank", "banking", "interest rates", "credit", "mortgage", "insurance"],
    "Energy": ["energy", "", "gas", "petroleum", "renewable energy"],
    "Health Care": ["health care", "pharma", "pharmaceutical", "biotech", "medical"],
    "Consumer": ["consumer", "retail", "e-commerce", "spending", "grocery"]
}

GENERAL_IMPORTANT_TERMS = ["ipo", "initial public offering", "listing", "go public", "earnings", "guidance", "regulation", "m&a", "merger", "acquisition", "product launch", "innovation", "dividend", "split"]

import feedparser

feed = feedparser.parse("https://www.cnbc.com/id/100003114/device/rss/rss.html")

articles = []

for entry in feed.entries[:20]:
    articles.append({
        "title": entry.title,
        "summary": getattr(entry, 'summary', ''),
        "link": entry.link # Add the article link
    })

print(f"Pulled {len(articles)} articles")
articles[:3]

def is_relevant(article):
    text = (article["title"] + " " + article["summary"]).lower()

    # Check for any portfolio holding or sector keyword
    for priority_level in PORTFOLIO_HOLDINGS.values():
        for company_keywords in priority_level.values():
            if any(k.lower() in text for k in company_keywords):
                return True
    for sector_keywords_list in SECTOR_KEYWORDS.values():
        if any(k.lower() in text for k in sector_keywords_list):
            return True
    if any(term.lower() in text for term in GENERAL_IMPORTANT_TERMS):
        return True

    return False

def score_article(article):
    text = (article["title"] + " " + article["summary"]).lower()
    score = 0

    # Score based on portfolio priority
    for company, keywords in PORTFOLIO_HOLDINGS["TOP_PRIORITY"].items():
        if any(k.lower() in text for k in keywords): score += 5
    for company, keywords in PORTFOLIO_HOLDINGS["HIGH_PRIORITY"].items():
        if any(k.lower() in text for k in keywords): score += 3
    for company, keywords in PORTFOLIO_HOLDINGS["MEDIUM_PRIORITY"].items():
        if any(k.lower() in text for k in keywords): score += 1

    # Score based on sector relevance (higher for heavily exposed sectors)
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Tech"]): score += 4 # Very high exposure
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Financials"]): score += 2
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Energy"]): score += 2
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Health Care"]): score += 1
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Consumer"]): score += 1

    # Score based on general important terms
    for term in GENERAL_IMPORTANT_TERMS:
        if term.lower() in text: score += 2

    return score


relevant_articles = [a for a in articles if is_relevant(a)]

print(f"Found {len(relevant_articles)} relevant articles")

for article in relevant_articles:
    article["score"] = score_article(article)

sorted_articles = sorted(relevant_articles, key=lambda x: x["score"], reverse=True)

# Limit to avoid hitting API limits and to focus on top news
top_articles = sorted_articles[:5] # Limit to top 5 for detailed analysis

print("\nTop articles to analyze:")
for a in top_articles:
    print("-", a["title"], "(Score:", a["score"],")")

def analyze_sector_article(article, sector):
    # Updated prompt to focus Q&A on mega-caps and broaden industry themes
    prompt = f"""
Analyze the following news article for a research report on the {sector} sector.
Focus on broad industry trends, opportunities, and risks.

IMPORTANT: Identify the most important stocks or ETFs mentioned or relevant to this news (Name and Ticker).

CUSTOMER MARKET SENTIMENT:
Identify the prevailing mood of consumers or retail investors based on this news. Is it bullish, bearish, fearful, or optimistic? Provide a brief justification.

ADVISOR Q&A INSTRUCTIONS:
Generate 4-5 high-quality questions and answers.
- CRITICAL: Only generate specific stock/ticker questions if they involve major industry leaders (e.g., AAPL, AMZN, MSFT, GOOGL, NVDA, JPM, XOM).
- For all other news, focus HEAVILY on broad sector themes, macro trends, regulatory shifts, and 'big picture' industry implications.

Output JSON structure:
{{
  "sector_headlines": [{{"headline": "...", "relevance": "...", "url": "..."}}],
  "market_sentiment": {{"mood": "...", "brief_summary": "..."}},
  "industry_themes": [{{"theme": "...", "impact": "..."}}],
  "hottest_sector_stocks": [{{"name": "...", "ticker": "...", "reason": "Why it's hot right now"}}],
  "risks": [{{"risk": "...", "catalyst": "..."}}],
  "opportunities": [{{"opportunity": "...", "catalyst": "..."}}],
  "client_questions": [{{"question": "...", "answer": "..."}}]
}}

ARTICLE:
Title: {article['title']}
Summary: {article.get('summary', '')}
URL: {article['link']}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"}
    )
    return response.choices[0].message.content

def is_relevant(article):
    text = (article["title"] + " " + article["summary"]).lower()

    # Check for any portfolio holding or sector keyword
    for priority_level in PORTFOLIO_HOLDINGS.values():
        for company_keywords in priority_level.values():
            if any(k.lower() in text for k in company_keywords):
                return True
    for sector_keywords_list in SECTOR_KEYWORDS.values():
        if any(k.lower() in text for k in sector_keywords_list):
            return True
    if any(term.lower() in text for term in GENERAL_IMPORTANT_TERMS):
        return True

    return False

def score_article(article):
    text = (article["title"] + " " + article["summary"]).lower()
    score = 0

    # Score based on portfolio priority
    for company, keywords in PORTFOLIO_HOLDINGS["TOP_PRIORITY"].items():
        if any(k.lower() in text for k in keywords): score += 5
    for company, keywords in PORTFOLIO_HOLDINGS["HIGH_PRIORITY"].items():
        if any(k.lower() in text for k in keywords): score += 3
    for company, keywords in PORTFOLIO_HOLDINGS["MEDIUM_PRIORITY"].items():
        if any(k.lower() in text for k in keywords): score += 1

    # Score based on sector relevance (higher for heavily exposed sectors)
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Tech"]): score += 4 # Very high exposure
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Financials"]): score += 2
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Energy"]): score += 2
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Health Care"]): score += 1
    if any(k.lower() in text for k in SECTOR_KEYWORDS["Consumer"]): score += 1

    # Score based on general important terms
    for term in GENERAL_IMPORTANT_TERMS:
        if term.lower() in text: score += 2

    return score


relevant_articles = [a for a in articles if is_relevant(a)]

print(f"Found {len(relevant_articles)} relevant articles")

for article in relevant_articles:
    article["score"] = score_article(article)

sorted_articles = sorted(relevant_articles, key=lambda x: x["score"], reverse=True)

# Limit to avoid hitting API limits and to focus on top news
top_articles = sorted_articles[:5] # Limit to top 5 for detailed analysis

print("\nTop articles to analyze:")
for a in top_articles:
    print("-", a["title"], "(Score:", a["score"],")")

"""### Sector Mapping and Guardian API Setup
We'll define the keywords for the 11 sectors and create a function to fetch news from The Guardian.
"""

SECTOR_DEFINITIONS = {
    "Information Technology": ["software", "semiconductor", "hardware", "cloud", "AI", "SaaS", "chips", "cybersecurity"],
    "Financials": ["banking", "insurance", "investment", "interest rates", "fed", "mortgage", "fintech"],
    "Communication Services": ["telecom", "social media", "streaming", "advertising", "broadband", "5G"],
    "Consumer Discretionary": ["retail", "automotive", "e-commerce", "luxury", "travel", "hospitality"],
    "Health Care": ["biotech", "pharma", "medical devices", "healthcare", "hospitals", "drug discovery"],
    "Industrials": ["manufacturing", "aerospace", "defense", "logistics", "construction", "machinery"],
    "Consumer Staples": ["grocery", "beverages", "household goods", "tobacco", "agriculture"],
    "Energy": ["oil", "gas", "renewable", "solar", "wind", "drilling", "pipeline"],
    "Utilities": ["electricity", "water", "waste management", "natural gas", "renewables"],
    "Materials": ["mining", "chemicals", "steel", "lumber", "packaging", "metals"],
    "Real Estate": ["REIT", "property", "commercial real estate", "residential", "leasing"]
}

import os

GUARDIAN_API_KEY = os.environ["GUARDIAN_API_KEY"]

import requests

def fetch_guardian_news(query):
    url = (
        f"https://content.guardianapis.com/search"
        f"?q={query}"
        f"&api-key={GUARDIAN_API_KEY}"
        f"&show-fields=headline,trailText"
    )

    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()

        return [
            {
                "title": item["fields"]["headline"],
                "summary": item["fields"].get("trailText", ""),
                "link": item["webUrl"]
            }
            for item in data["response"]["results"]
        ]

    return []

"""### Sector-Specific Analysis Logic
This cell handles the interactive selection and triggers the new analysis pipeline.
"""

import json

# @title Sector Research Input
user_input = "Finance" # @param {type:"string"}

# Map common shorthand/aliases to the formal sector keys
SECTOR_ALIASES = {
    "tech": "Information Technology",
    "it": "Information Technology",
    "finance": "Financials",
    "banking": "Financials",
    "comm": "Communication Services",
    "discretionary": "Consumer Discretionary",
    "health": "Health Care",
    "healthcare": "Health Care",
    "pharma": "Health Care",
    "staples": "Consumer Staples",
    "consumer": "Consumer Discretionary", # Defaulting to discretionary if ambiguous
    "industrials": "Industrials",
    "energy": "Energy",
    "utilities": "Utilities",
    "materials": "Materials",
    "real estate": "Real Estate",
    "reit": "Real Estate"
}

# 1. Normalize input using aliases or direct matches
normalized_input = user_input.lower().strip()
selected_sector = SECTOR_ALIASES.get(normalized_input)

# 2. If not in aliases, try to find a partial match in the main keys
if not selected_sector:
    selected_sector = next((s for s in SECTOR_DEFINITIONS if s.lower() == normalized_input), user_input)

if selected_sector not in SECTOR_DEFINITIONS:
    print(f"⚠️ Warning: '{user_input}' is not in the standard mapping. Analysis might be less precise.")
else:
    print(f"✅ Sector identified as: {selected_sector}")

# 3. Gather and filter news
cnbc_articles = articles
guardian_articles = fetch_guardian_news(selected_sector)
all_news_pool = cnbc_articles + guardian_articles

def get_sector_score(article, sector):
    keywords = SECTOR_DEFINITIONS.get(sector, [sector])
    text = (article['title'] + " " + article.get('summary', '')).lower()
    match_count = sum(1 for k in keywords if k.lower() in text)
    return match_count

sector_news = [a for a in all_news_pool if get_sector_score(a, selected_sector) > 0]
for a in sector_news:
    a['score'] = get_sector_score(a, selected_sector)

top_sector_articles = sorted(sector_news, key=lambda x: x['score'], reverse=True)[:8]

print(f"Analyzing {len(top_sector_articles)} high-relevance articles for {selected_sector}...")

def basic_analysis(article):
    return json.dumps({
        "portfolio_relevant_headlines": [],
        "key_themes_impacting_portfolio": [],
        "holding_specific_watchlist": {
            "high_impact": [],
            "medium_impact": []
        },
        "risks_to_watch_today": [
            {"risk": f"Could not analyze article: {article['title']}", "catalyst": "LLM analysis failed"}
        ],
        "opportunities_positive_catalysts": [],
        "potential_client_questions": []
    })

results = []

for article in top_articles:
    print("Processing:", article["title"])

    try:
        analysis = analyze_sector_article(article, selected_sector)
    except Exception as e:
        print(f"⚠️ Groq failed: {e}, using fallback")
        analysis = basic_analysis(article)

    results.append(
        {
            "title": article["title"],
            "analysis": analysis
        }
    )

print("✅ Done")

report_data = {
    "headlines": [],
    "themes": [],
    "stocks": {},
    "risks": [],
    "opps": [],
    "questions": [],
    "sentiment": []
}

for a in top_sector_articles:
    try:
        raw_res = analyze_sector_article(a, selected_sector)
        res = json.loads(raw_res)

        # Add hottest stocks without duplicates
        for stock in res.get("hottest_sector_stocks", []):
            ticker = stock.get("ticker", "").upper()

            if ticker and ticker not in report_data["stocks"]:
                report_data["stocks"][ticker] = {
                    "name": stock.get("name", ""),
                    "reason": stock.get("reason", "")
                }

        print("DEBUG ARTICLE:", a["title"])
        print("DEBUG TYPE:", type(res))
        print("DEBUG HEADLINES:", res.get("sector_headlines", []))

        report_data["headlines"].extend(res.get("sector_headlines", []))
        report_data["themes"].extend(res.get("industry_themes", []))
        report_data["risks"].extend(res.get("risks", []))
        report_data["opps"].extend(res.get("opportunities", []))
        report_data["questions"].extend(res.get("client_questions", []))

        if "market_sentiment" in res:
            report_data["sentiment"].append(res["market_sentiment"])

        for s in res.get("hottest_sector_stocks", []):
            key = s["ticker"].upper()

            if key not in report_data["stocks"]:
                report_data["stocks"][key] = {
                    "name": s["name"],
                    "reason": s["reason"]
                }
    except Exception as e:
        print(f"Error processing {a['title']}: {e}")

from datetime import datetime

timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

# -----------------------------
# Build Sections
# -----------------------------

stocks_html = ""

for ticker, data in report_data["stocks"].items():
    stocks_html += f"""
    <div class="card">
        <h3>{data['name']} ({ticker})</h3>
        <p>{data['reason']}</p>
    </div>
    """

headlines_html = ""

for h in report_data["headlines"][:5]:

    headline = h.get("headline", "No headline")
    url = h.get("url", "#")

    headlines_html += f"""
    <li style="margin-bottom:20px;">

        <div style="font-weight:bold;font-size:16px;">
            {headline}
        </div>

        <div style="margin-top:5px;">
            {url}               target="_blank"
               class="headline-link">
               Read Article →
            </a>
        </div>

    </li>
    """

risks_html = ""

for r in report_data["risks"][:5]:
    risks_html += f"""
    <li>
        <strong>{r['risk']}</strong><br>
        Catalyst: {r['catalyst']}
    </li>
    """

opportunities_html = ""

for o in report_data["opps"][:5]:
    opportunities_html += f"""
    <li>
        <strong>{o['opportunity']}</strong><br>
        Catalyst: {o['catalyst']}
    </li>
    """

qa_html = ""

for q in report_data["questions"]:
    qa_html += f"""
    <details>
        <summary>{q['question']}</summary>
        <p>{q['answer']}</p>
    </details>
    """

# Sentiment

if report_data["sentiment"]:

    moods = [
        s["mood"].upper()
        for s in report_data["sentiment"]
    ]

    primary_mood = max(set(moods), key=moods.count)

    sentiment_points = "".join([
        f"<li>{s['brief_summary']}</li>"
        for s in report_data["sentiment"][:5]
    ])

else:

    primary_mood = "NEUTRAL"

    sentiment_points = "<li>No clear sentiment detected.</li>"

sources_html = ""

used_urls = set()

for h in report_data["headlines"]:
    url = h.get("url")

    if url and url not in used_urls:
        used_urls.add(url)

        sources_html += f"""
        <li>
            {url}="_blank">
                {url}
            </a>
        </li>
        """

# -----------------------------
# Full HTML
# -----------------------------

html_report = f"""
<!DOCTYPE html>

<html>

<head>

<meta charset="utf-8">

<title>{selected_sector} Research Report</title>

<style>

body {{
    font-family: Arial, Helvetica, sans-serif;
    background: #f4f6f8;
    margin: 0;
    padding: 30px;
}}

.container {{
    max-width: 1200px;
    margin: auto;
}}

.header {{
    background: #0a3d62;
    color: white;
    padding: 25px;
    border-radius: 10px;
}}

.section {{
    background: white;
    padding: 20px;
    margin-top: 20px;
    border-radius: 10px;
    box-shadow: 0px 2px 6px rgba(0,0,0,.1);
}}

.grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(250px,1fr));
    gap: 15px;
}}

.card {{
    border-left: 4px solid #0a3d62;
    background: #fafafa;
    padding: 15px;
    border-radius: 8px;
}}

.headline-link {{
    color: #0a3d62;
    font-size: 11px;
    text-decoration: none;
}}

.headline-link:hover {{
    text-decoration: underline;
}}
.risk {{
    border-left: 5px solid #d63031;
}}

.opportunity {{
    border-left: 5px solid #00b894;
}}

.sentiment {{
    font-size: 22px;
    font-weight: bold;
    color: #0a3d62;
}}

details {{
    margin-bottom: 10px;
}}

summary {{
    cursor: pointer;
    font-weight: bold;
}}

.headline-link {{
    color: #0a3d62;
    font-size: 11px;
    text-decoration: none;
}}

.headline-link:hover {{
    text-decoration: underline;
}}

</style>

</head>

<body>

<div class="container">

<div class="header">
    <h1>{selected_sector} Sector Research Report</h1>
    <p>Generated: {timestamp}</p>
</div>

<div class="section">
    <h2>📈 Market Sentiment</h2>
    <div class="sentiment">{primary_mood}</div>
    <ul>
        {sentiment_points}
    </ul>
</div>

<div class="section">
    <h2>🔥 Stocks & ETFs to Watch</h2>
    <div class="grid">
        {stocks_html}
    </div>
</div>

<div class="section">
    <h2>📰 Top Headlines</h2>
    <ul>
        {headlines_html}
    </ul>
</div>

<div class="section risk">
    <h2>⚠ Risks</h2>
    <ul>
        {risks_html}
    </ul>
</div>

<div class="section opportunity">
    <h2>🚀 Opportunities</h2>
    <ul>
        {opportunities_html}
    </ul>
</div>

<div class="section">
    <h2>💬 Advisor Q&A</h2>
    {qa_html}
</div>

</div>

</body>

</html>
"""

with open(
    "advisor_report.html",
    "w",
    encoding="utf-8"
) as f:
    f.write(html_report)

print("✅ Report saved as advisor_report.html")
