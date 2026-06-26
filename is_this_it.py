# -*- coding: utf-8 -*-
"""Is This It.ipynb         # trigger scheduler

from groq import Groq

import os

client = Groq(api_key=os.environ["GROQ_API_KEY"])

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
    "Energy": ["energy", "oil", "gas", "petroleum", "renewable energy"],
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

import json

def analyze_article(article):
    prompt = f"""
You are helping financial advisors prepare for client questions about financial news that could affect client portfolios.
Analyze the provided article to identify the biggest financial news of the day and formulate appropriate responses, strictly adhering to the user's portfolio context and output format.

Here is the portfolio context for prioritization:
TOP PRIORITY (>=5% weight): NVIDIA (NVDA), Apple (AAPL), Alphabet (GOOGL), Microsoft (MSFT), Altria (MO)
HIGH PRIORITY (3-5%): AbbVie (ABBV), Bank of America (BAC), Meta (META), Cisco (CSCO), Lam Research (LRCX), Chevron (CVX), EOG Resources (EOG), JPMorgan Chase (JPM), Aflac (AFL), Kroger (KR), Garmin (GRMN), Spire (SR)
MEDIUM PRIORITY (1-3%): Amazon (AMZN), ADP (ADP), Booz Allen (BAH), Broadcom (AVGO), Citigroup (C), Comcast (CMCSA), Dollar General (DG), EQT (EQT), Federal Ag Mortgage (AGM), Flowserve (FLS), GE Vernova (GEV), Gilead (GILD), IBM (IBM), Mastercard (MA), Merck (MRK), Qualcomm (QCOM), Pfizer (PFE), Lockheed Martin (LMT), Cummins (CMI), Devon Energy (DVN), Lowe’s (LOW), Steel Dynamics (STLD), UGI (UGI), W.P. Carey (WPC), Wells Fargo (WFC), Unum (UNM)
Sector-level exposures: Tech (very high), Financials, Energy, Health Care, Consumer

Output a JSON object with the following structure. Each list should contain objects with relevant details.
If a section has no relevant information, provide an empty list for its value.

```json
{{
  "portfolio_relevant_headlines": [
    {{"headline": "Headline text", "relevance": "Concise explanation of relevance", "url": "Link to article"}}
  ],
  "key_themes_impacting_portfolio": [
    {{"theme": "Theme", "impact": "Impact on portfolio/holdings"}}
  ],
  "holding_specific_watchlist": {{
    "high_impact": [
      {{"ticker": "TICKER", "what_happened": "Summary of event", "why_it_matters": "Impact on holding/portfolio"}}
    ],
    "medium_impact": [
      {{"ticker": "TICKER", "what_happened": "Summary of event", "why_it_matters": "Impact on holding/portfolio"}}
    ]
  }},
  "risks_to_watch_today": [
    {{"risk": "Concrete risk", "catalyst": "Downside catalyst"}}
  ],
  "opportunities_positive_catalysts": [
    {{"opportunity": "Upside driver", "catalyst": "Positive catalyst"}}
  ],
  "potential_client_questions": [
    {{"question": "Potential client question", "answer": "Suggested advisor response"}}
  ]
}}
```

ARTICLE:
Title: {article['title']}
Summary: {article['summary']}
Article URL: {article['link']}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        response_format={"type": "json_object"} # Request JSON output explicitly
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
        analysis = analyze_article(article)
    except Exception as e:
        print(f"⚠️ Groq failed: {e}, using fallback")
        analysis = basic_analysis(article)

    results.append(
        {
            "title": article["title"],
            "analysis": analysis
        })

print("✅ Done")

import json

final_report_data = {
    "portfolio_relevant_headlines": [],
    "key_themes_impacting_portfolio": [],
    "holding_specific_watchlist": {
        "high_impact": [],
        "medium_impact": []
    },
    "risks_to_watch_today": [],
    "opportunities_positive_catalysts": [],
    "potential_client_questions": []
}

# Initialize a list to store all sources for the new section
report_sources = []

# Consolidated holdings for deduplication
consolidated_holdings = {}

# Aggregate analysis from all articles
for r in results:
    try:
        analysis_json = json.loads(r['analysis'])

        # Aggregate headlines and extract sources
        for headline_item in analysis_json.get("portfolio_relevant_headlines", []):
            final_report_data["portfolio_relevant_headlines"].append({
                "headline": headline_item.get('headline'),
                "relevance": headline_item.get('relevance', 'No specific relevance provided.')
            })
            if 'url' in headline_item and headline_item['url']:
                report_sources.append({"headline": headline_item['headline'], "url": headline_item['url']})

        # Aggregate key themes
        final_report_data["key_themes_impacting_portfolio"].extend(analysis_json.get("key_themes_impacting_portfolio", []))

        # Process holding-specific watchlist for consolidation
        for impact_type, items in analysis_json.get("holding_specific_watchlist", {}).items():
            if impact_type in ["high_impact", "medium_impact"]:
                for item in items:
                    ticker = item['ticker']
                    what_happened = item['what_happened']
                    why_it_matters = item['why_it_matters']

                    if ticker not in consolidated_holdings:
                        consolidated_holdings[ticker] = {
                            'impact_level': impact_type,
                            'details': []
                        }
                    else:
                        # Upgrade to high_impact if any high_impact event is found
                        if impact_type == 'high_impact':
                            consolidated_holdings[ticker]['impact_level'] = 'high_impact'

                    # Avoid adding duplicate details for the same ticker from the same article
                    detail_exists = False
                    for detail in consolidated_holdings[ticker]['details']:
                        if detail['what_happened'] == what_happened and detail['why_it_matters'] == why_it_matters:
                            detail_exists = True
                            break
                    if not detail_exists:
                        consolidated_holdings[ticker]['details'].append({
                            'what_happened': what_happened,
                            'why_it_matters': why_it_matters
                        })

        # Aggregate risks
        final_report_data["risks_to_watch_today"].extend(analysis_json.get("risks_to_watch_today", []))

        # Aggregate opportunities
        final_report_data["opportunities_positive_catalysts"].extend(analysis_json.get("opportunities_positive_catalysts", []))

        # Aggregate potential client questions
        final_report_data["potential_client_questions"].extend(analysis_json.get("potential_client_questions", []))

    except json.JSONDecodeError as e:
        print(f"Warning: Could not parse JSON for article '{r['title']}': {e}. Skipping aggregation for this article.")

# Populate final_report_data from consolidated_holdings
# Reset the lists first, as consolidated_holdings now holds the final structure
final_report_data["holding_specific_watchlist"]["high_impact"] = []
final_report_data["holding_specific_watchlist"]["medium_impact"] = []

for ticker, data in consolidated_holdings.items():
    entry = {
        "ticker": ticker,
        "details": data['details'] # Store the list of detail dictionaries directly
    }
    if data['impact_level'] == 'high_impact':
        final_report_data["holding_specific_watchlist"]["high_impact"].append(entry)
    else:
        final_report_data["holding_specific_watchlist"]["medium_impact"].append(entry)

# --- Format the final report ---
report_output = "📢 **Advisor Intelligence Report**\n\n"

# PORTFOLIO-RELEVANT HEADLINES
if final_report_data["portfolio_relevant_headlines"]:
    report_output += "---\n🔹 **PORTFOLIO-RELEVANT HEADLINES**\n"
    for item in final_report_data["portfolio_relevant_headlines"][:10]: # Limit to top 10
        report_output += f"- **{item['headline']}**: {item.get('relevance', 'No specific relevance provided.')}\n"
    report_output += "\n"

# KEY THEMES IMPACTING THE PORTFOLIO
if final_report_data["key_themes_impacting_portfolio"]:
    report_output += "---\n🔹 **KEY THEMES IMPACTING THE PORTFOLIO**\n"
    for item in final_report_data["key_themes_impacting_portfolio"]:
        report_output += f"- **{item['theme']}**: {item['impact']}\n"
    report_output += "\n"

# HOLDING-SPECIFIC WATCHLIST
if final_report_data["holding_specific_watchlist"]["high_impact"] or final_report_data["holding_specific_watchlist"]["medium_impact"]:
    report_output += "---\n🔹 **HOLDING-SPECIFIC WATCHLIST**\n"
    if final_report_data["holding_specific_watchlist"]["high_impact"]:
        report_output += "- **High Impact Holdings**\n" # Clearer header
        for item in final_report_data["holding_specific_watchlist"]["high_impact"]:
            report_output += f"  - **{item['ticker']}**\n" # Just the ticker
            for detail in item['details']: # Iterate through details
                # Ensure each detail is on its own sub-bullet line
                report_output += f"    - What happened: {detail['what_happened']}\n"
                report_output += f"    - Why it matters: {detail['why_it_matters']}\n"
            report_output += "\n" # Add a blank line after each ticker's details for separation
    if final_report_data["holding_specific_watchlist"]["medium_impact"]:
        report_output += "- **Medium Impact Holdings**\n" # Clearer header
        for item in final_report_data["holding_specific_watchlist"]["medium_impact"]:
            report_output += f"  - **{item['ticker']}**\n" # Just the ticker
            for detail in item['details']: # Iterate through details
                # Ensure each detail is on its own sub-bullet line
                report_output += f"    - What happened: {detail['what_happened']}\n"
                report_output += f"    - Why it matters: {detail['why_it_matters']}\n"
            report_output += "\n" # Add a blank line after each ticker's details for separation

# RISKS TO WATCH TODAY
if final_report_data["risks_to_watch_today"]:
    report_output += "---\n🔹 **RISKS TO WATCH TODAY**\n"
    for item in final_report_data["risks_to_watch_today"]:
        report_output += f"- **{item['risk']}**: {item['catalyst']}\n"
    report_output += "\n"

# OPPORTUNITIES / POSITIVE CATALYSTS
if final_report_data["opportunities_positive_catalysts"]:
    report_output += "---\n🔹 **OPPORTUNITIES / POSITIVE CATALYSTS**\n"
    for item in final_report_data["opportunities_positive_catalysts"]:
        report_output += f"- **{item['opportunity']}**: {item['catalyst']}\n"
    report_output += "\n"

# POTENTIAL CLIENT QUESTIONS
if final_report_data["potential_client_questions"]:
    report_output += "---\n🔹 **POTENTIAL CLIENT QUESTIONS**\n"
    # Limit to 6-8 questions and add extra newline for spacing
    for item in final_report_data["potential_client_questions"][:8]:
        report_output += f"- **Q**: {item['question']}\n  **A**: {item['answer']}\n\n"
    report_output += "\n"

# NEW: SOURCES SECTION
if report_sources:
    report_output += "---\n###### **SOURCES**\n" # Smaller headline for sources
    for source_item in report_sources:
        report_output += f"- [{source_item['headline']}]({source_item['url']})\n"
    report_output += "\n"

report = report_output
print(report)

with open("advisor_report.txt", "w") as f:
    f.write(report)

print("✅ Report saved as advisor_report.txt")

import os
import smtplib
from email.mime.text import MIMEText
from email.utils import formatdate

def send_email(recipient_email, subject, body):
    sender_email = os.environ["EMAIL_USER"]
    app_password = os.environ["EMAIL_PASS"]

    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = subject
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Date'] = formatdate(localtime=True)
    msg['MIME-Version'] = '1.0'

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)

        print(f"✅ Email sent successfully to {recipient_email}!")

    except Exception as e:
        print(f"❌ Failed to send email: {e}")

# Replace 'your_recipient_email@example.com' with the actual recipient's email address
recipient_email = 'luke.barnett@captrust.com'
email_subject = 'Advisor Intelligence Report'

send_email(recipient_email, email_subject, report)

print("✅ Script completed successfully")
