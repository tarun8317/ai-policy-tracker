"""
normalizer.py
Data normalization module for standardizing state names, ISO dates, text cleaning,
and taxonomy classification.
"""

import re
from datetime import datetime

STATE_ALIAS_MAP = {
    "UP": "Uttar Pradesh",
    "UTTAR PRADESH": "Uttar Pradesh",
    "UTTAR-PRADESH": "Uttar Pradesh",
    "UTTARPRADESH": "Uttar Pradesh",
    "LUCKNOW": "Uttar Pradesh",
    "TS": "Telangana",
    "TELANGANA STATE": "Telangana",
    "TELANGANA": "Telangana",
    "HYDERABAD": "Telangana",
    "TN": "Tamil Nadu",
    "TAMILNADU": "Tamil Nadu",
    "TAMIL NADU": "Tamil Nadu",
    "CHENNAI": "Tamil Nadu",
    "KA": "Karnataka",
    "KARNATAKA": "Karnataka",
    "BENGALURU": "Karnataka",
    "BANGALORE": "Karnataka",
    "MH": "Maharashtra",
    "MAHARASHTRA": "Maharashtra",
    "MUMBAI": "Maharashtra",
    "KL": "Kerala",
    "KERALA": "Kerala",
    "KOCHI": "Kerala",
    "THIRUVANANTHAPURAM": "Kerala",
    "GJ": "Gujarat",
    "GUJARAT": "Gujarat",
    "GIFT CITY": "Gujarat",
    "ODISHA": "Odisha",
    "ORISSA": "Odisha",
    "BHUBANESWAR": "Odisha",
    "PB": "Punjab",
    "PUNJAB": "Punjab",
    "HR": "Haryana",
    "HARYANA": "Haryana",
    "DL": "Delhi",
    "DELHI": "Delhi",
    "NCR": "Delhi",
    "AP": "Andhra Pradesh",
    "ANDHRA PRADESH": "Andhra Pradesh"
}

TAXONOMY_KEYWORDS = {
    "Policy & Strategy": [
        "policy", "mission", "strategy", "roadmap", "framework", "vision", "cabinet approves",
        "guideline", "masterplan", "blueprint", "task force", "advisory council"
    ],
    "Ethics & Governance": [
        "ethical", "ethics", "safe", "bias", "audit", "governance guidelines", "responsible ai",
        "privacy", "surveillance regulation"
    ],
    "Infrastructure & CoE": [
        "ai city", "center of excellence", "centre of excellence", "coe", "data center",
        "hub", "park", "infrastructure", "c4ir", "innovation institute", "lab"
    ],
    "MoUs & Partnerships": [
        "mou", "partner", "collaborate", "tie up", "ties up", "agreement", "google",
        "microsoft", "meta", "ibm", "nvidia", "iisc", "iit", "wef"
    ],
    "Governance & Public Services": [
        "public service", "e-governance", "traffic", "police", "healthcare", "phc",
        "hospital", "agriculture", "farmer", "crop", "disaster", "cyclone", "citizen",
        "chatbot", "attendance", "facial recognition", "diagnostic"
    ],
    "Budget & Investments": [
        "budget", "allocates", "fund", "investment", "crore", "cr", "subsidy", "incentive",
        "funding", "venture"
    ],
    "Skills & Talent": [
        "skilling", "upskill", "train", "students", "school", "curriculum", "teacher",
        "talent", "youth", "education", "literacy", "humanoid"
    ]
}

def normalize_state(raw_state_str):
    """
    Normalizes state string into canonical Indian state name.
    """
    if not raw_state_str:
        return "Unknown"
    
    clean_str = raw_state_str.strip().upper()
    if clean_str in STATE_ALIAS_MAP:
        return STATE_ALIAS_MAP[clean_str]
    
    # Fuzzy substring lookup in alias keys
    for key, canonical in STATE_ALIAS_MAP.items():
        if key in clean_str:
            return canonical
            
    return raw_state_str.strip().title()

def normalize_date(raw_date_str):
    """
    Normalizes raw date strings into standard ISO format (YYYY-MM-DD)
    and returns date_precision ('exact', 'month', or 'year').
    """
    if not raw_date_str:
        return "2024-01-01", "year"
    
    raw_clean = str(raw_date_str).strip()
    
    # Try ISO YYYY-MM-DD
    iso_match = re.search(r'(\d{4})-(\d{2})-(\d{2})', raw_clean)
    if iso_match:
        return iso_match.group(0), "exact"
        
    # Try DD/MM/YYYY or DD-MM-YYYY
    dmy_match = re.search(r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})', raw_clean)
    if dmy_match:
        day, month, year = dmy_match.groups()
        return f"{year}-{int(month):02d}-{int(day):02d}", "exact"
        
    # Try Month YYYY (e.g. Sept 2024, July 2024, March 2025)
    month_year_match = re.search(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[\s,-]+(\d{4})', raw_clean, re.I)
    if month_year_match:
        m_str, y_str = month_year_match.groups()
        try:
            m_num = datetime.strptime(m_str[:3], "%b").month
            return f"{y_str}-{m_num:02d}-01", "month"
        except:
            pass
            
    # Try Year only (e.g. 2024)
    year_match = re.search(r'\b(202[0-6])\b', raw_clean)
    if year_match:
        return f"{year_match.group(1)}-01-01", "year"
        
    return "2024-06-01", "approximate"

def classify_taxonomy(headline, summary=""):
    """
    Classifies an AI policy item into standardized taxonomy categories based on content keywords.
    """
    text = (headline + " " + summary).lower()
    
    scores = {}
    for cat, keywords in TAXONOMY_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if kw in text:
                score += 1
        if score > 0:
            scores[cat] = score
            
    if scores:
        # Return category with highest keyword hit count
        sorted_cats = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_cats[0][0]
        
    return "Policy & Strategy"

def clean_text(text):
    """
    Strips HTML tags, redundant spaces, and trailing publication source tags.
    """
    if not text:
        return ""
    # Strip HTML tags
    clean = re.sub(r'<[^>]+>', '', text)
    # Strip trailing news outlet attribution like "- The Hindu"
    clean = re.sub(r'\s*-\s*[A-Z][A-Za-z\s]+$', '', clean)
    # Strip extra whitespace
    clean = re.sub(r'\s+', ' ', clean).strip()
    return clean

def normalize_record(raw_record):
    """
    Full record normalization pipeline.
    """
    norm_state = normalize_state(raw_record.get("state", ""))
    norm_date, date_precision = normalize_date(raw_record.get("date") or raw_record.get("raw_date", ""))
    headline = clean_text(raw_record.get("headline", ""))
    summary = clean_text(raw_record.get("summary", ""))
    
    # Classify taxonomy if missing or generic
    category = raw_record.get("category")
    if not category or category == "Policy & Strategy":
        category = classify_taxonomy(headline, summary)
        
    return {
        "state": norm_state,
        "headline": headline,
        "date": norm_date,
        "date_precision": date_precision,
        "source_name": clean_text(raw_record.get("source_name", "News Outlet")),
        "source_url": raw_record.get("source_url", ""),
        "summary": summary,
        "category": category,
        "raw_date": raw_record.get("raw_date", norm_date)
    }

if __name__ == "__main__":
    test_rec = {
        "state": "UP",
        "headline": "Lucknow to be developed as India's first AI City - Business Standard",
        "date": "27-12-2023",
        "source_name": "Business Standard",
        "source_url": "http://example.com",
        "summary": "UP government approves plans for India's first AI City",
        "category": "Policy & Strategy"
    }
    print(normalize_record(test_rec))
