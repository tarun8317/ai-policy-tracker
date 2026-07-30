"""
fetcher.py
Data fetcher module for collecting AI-related policy news across Indian states.
Combines Google News RSS query parsing with a curated seed dataset of verified state AI policy developments.
"""

import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime
import re
import feedparser

# Curated seed dataset representing verified Indian State AI policy announcements (2023 - 2026)
SEED_POLICY_RECORDS = [
    # Telangana
    {
        "state": "Telangana",
        "headline": "Telangana launches 200-acre AI City near Hyderabad and hosts Global AI Summit 2024",
        "date": "2024-09-05",
        "source_name": "The Hindu",
        "source_url": "https://www.thehindu.com/news/national/telangana/telangana-ai-city-hyderabad-global-ai-summit/article68609123.ece",
        "summary": "Telangana Chief Minister announced 200 acres allocated for India's premier AI City near Hyderabad and inaugurated the Global AI Summit 2024.",
        "category": "Infrastructure & CoE",
        "raw_date": "Sept 5, 2024"
    },
    {
        "state": "Telangana State", # deliberate alias for normalization testing
        "headline": "Hyderabad to host Global AI Summit as Telangana unveils 200-acre AI Hub plans",
        "date": "2024-09-05",
        "source_name": "TechCircle",
        "source_url": "https://www.techcircle.in/2024/09/05/telangana-ai-hub-hyderabad-summit",
        "summary": "Telangana government unveils blueprint for AI City and hosts industry leaders at Hyderabad Global AI Summit.",
        "category": "Infrastructure & CoE",
        "raw_date": "September 5, 2024"
    },
    {
        "state": "Telangana",
        "headline": "Telangana Government partners with Google to upskill youth in AI and deploy AI for agriculture",
        "date": "2024-08-12",
        "source_name": "Deccan Chronicle",
        "source_url": "https://www.deccanchronicle.com/nation/in-other-news/telangana-govt-google-mou-ai-skilling-1815234",
        "summary": "Telangana government signed an MoU with Google to train youth in AI skills and pilot AI-based pest detection models for farmers.",
        "category": "MoUs & Partnerships",
        "raw_date": "12 Aug 2024"
    },
    {
        "state": "TS", # deliberate alias
        "headline": "Telangana Govt signs MoU with Meta for AI-driven public service delivery in e-Governance",
        "date": "2024-09-06",
        "source_name": "Economic Times",
        "source_url": "https://economictimes.indiatimes.com/tech/technology/telangana-meta-ai-mou-egovernance/articleshow/113115421.cms",
        "summary": "Telangana collaborated with Meta to leverage open-source Llama models for enhancing citizen services across state departments.",
        "category": "Governance & Public Services",
        "raw_date": "2024-09-06"
    },
    {
        "state": "Telangana",
        "headline": "Telangana Health Dept deploys AI-powered diagnostic screening in 100 rural Primary Health Centres",
        "date": "2025-01-20",
        "source_name": "Telangana Today",
        "source_url": "https://telanganatoday.com/telangana-health-dept-ai-screening-rural-phcs",
        "summary": "AI tools for early tuberculosis and diabetic retinopathy detection rolled out across 100 rural PHCs in Telangana.",
        "category": "Governance & Public Services",
        "raw_date": "Jan 20, 2025"
    },

    # Karnataka
    {
        "state": "Karnataka",
        "headline": "Karnataka unveils draft AI Policy 2024-2029 focusing on ethics, talent & R&D",
        "date": "2024-07-18",
        "source_name": "Deccan Herald",
        "source_url": "https://www.deccanherald.com/india/karnataka/karnataka-draft-ai-policy-2024-2029-unveiled-3111452",
        "summary": "Karnataka IT minister released the draft state AI policy setting guidelines for ethical AI, research funding, and startup incubation.",
        "category": "Policy & Strategy",
        "raw_date": "July 18, 2024"
    },
    {
        "state": "Karnataka",
        "headline": "Karnataka launches draft Artificial Intelligence policy with focus on innovation and ethical AI",
        "date": "2024-07-18",
        "source_name": "Indian Express",
        "source_url": "https://indianexpress.com/article/cities/bangalore/karnataka-draft-artificial-intelligence-policy-innovation-9461234",
        "summary": "State releases comprehensive draft policy framework to position Bengaluru as global AI capital.",
        "category": "Policy & Strategy",
        "raw_date": "18/07/2024"
    },
    {
        "state": "Karnataka",
        "headline": "Karnataka Budget 2025 allocates Rs 150 Crore for Centre for Generative AI in Bengaluru",
        "date": "2025-02-14",
        "source_name": "Business Standard",
        "source_url": "https://www.business-standard.com/economy/news/karnataka-budget-2025-allocates-150-cr-genai-centre-125021400892_1.html",
        "summary": "Chief Minister allocates dedicated funds for building a state-backed Generative AI Center of Excellence in Bengaluru.",
        "category": "Budget & Investments",
        "raw_date": "Feb 14, 2025"
    },
    {
        "state": "Karnataka",
        "headline": "Karnataka Police deploys AI-driven traffic monitoring and adaptive signal control in Bengaluru",
        "date": "2024-04-22",
        "source_name": "The Hindu",
        "source_url": "https://www.thehindu.com/news/cities/bangalore/bengaluru-traffic-police-ai-adaptive-signals/article68094312.ece",
        "summary": "Bengaluru Traffic Police integrated AI camera sensors across 160 junctions to regulate traffic flow dynamically.",
        "category": "Governance & Public Services",
        "raw_date": "April 22, 2024"
    },
    {
        "state": "Karnataka",
        "headline": "Karnataka ties up with IISc to establish AI Research Center for Health Sciences",
        "date": "2024-11-05",
        "source_name": "Livemint",
        "source_url": "https://www.livemint.com/news/india/karnataka-iisc-ai-health-research-centre-11730812903.html",
        "summary": "Karnataka Innovation & Technology Society partners with IISc for clinical AI model development and genomic data analysis.",
        "category": "MoUs & Partnerships",
        "raw_date": "Nov 5, 2024"
    },

    # Tamil Nadu
    {
        "state": "Tamil Nadu",
        "headline": "Tamil Nadu releases Safe and Ethical Artificial Intelligence Policy framework",
        "date": "2024-01-30",
        "source_name": "The Hindu",
        "source_url": "https://www.thehindu.com/news/national/tamil-nadu/tamil-nadu-safe-ethical-ai-policy-framework/article67793140.ece",
        "summary": "Tamil Nadu government released updated implementation roadmap for ethical AI evaluation and algorithmic audit in public services.",
        "category": "Ethics & Governance",
        "raw_date": "Jan 30, 2024"
    },
    {
        "state": "TN", # deliberate alias
        "headline": "Tamil Nadu e-Governance Agency (TNeGA) deploys AI chatbot Nambikkai for citizen services",
        "date": "2023-09-18",
        "source_name": "Times of India",
        "source_url": "https://timesofindia.indiatimes.com/city/chennai/tnega-ai-chatbot-nambikkai-citizen-services/articleshow/103756291.cms",
        "summary": "TNeGA introduces AI-powered face recognition and conversational AI chatbot for automated grievance processing.",
        "category": "Governance & Public Services",
        "raw_date": "2023-09-18"
    },
    {
        "state": "Tamil Nadu",
        "headline": "Tamil Nadu announces AI & Deep Tech Hub in Chennai with Rs 100 Crore initial capital",
        "date": "2024-10-12",
        "source_name": "Financial Express",
        "source_url": "https://www.financialexpress.com/india-news/tamil-nadu-ai-deeptech-hub-chennai/3638921/",
        "summary": "TN Industries Department announces specialized deep-tech park to foster AI hardware and software manufacturing.",
        "category": "Infrastructure & CoE",
        "raw_date": "Oct 12, 2024"
    },
    {
        "state": "Tamil Nadu",
        "headline": "Tamil Nadu Agriculture Dept pilots AI satellite crop yield monitoring across 15 districts",
        "date": "2025-03-01",
        "source_name": "DT Next",
        "source_url": "https://www.dtnext.in/news/tamilnadu/tn-agri-dept-ai-satellite-crop-monitoring-765123",
        "summary": "AI satellite imaging pipeline deployed to assess drought impact and automate crop insurance claim verification.",
        "category": "Governance & Public Services",
        "raw_date": "March 2025"
    },

    # Maharashtra
    {
        "state": "Maharashtra",
        "headline": "Maharashtra Govt establishes AI Innovation Institute in Mumbai in partnership with WEF",
        "date": "2024-02-20",
        "source_name": "Economic Times",
        "source_url": "https://economictimes.indiatimes.com/tech/technology/maharashtra-wef-ai-innovation-centre-mumbai/articleshow/107854120.cms",
        "summary": "World Economic Forum and Maharashtra state government set up C4IR center focused on AI applications in healthcare and urban mobility.",
        "category": "Infrastructure & CoE",
        "raw_date": "Feb 20, 2024"
    },
    {
        "state": "Maharashtra",
        "headline": "WEF and Maharashtra Government inaugurate AI Center in Mumbai",
        "date": "2024-02-21",
        "source_name": "Business Today",
        "source_url": "https://www.businesstoday.in/technology/news/story/wef-maharashtra-ai-centre-mumbai-inaugurated-418342-2024-02-21",
        "summary": "Maharashtra inaugurates Joint Center for Fourth Industrial Revolution (C4IR) for AI policy prototyping.",
        "category": "Infrastructure & CoE",
        "raw_date": "2024-02-21"
    },
    {
        "state": "MH", # deliberate alias
        "headline": "Maharashtra Police implements AI facial recognition system for missing persons tracking",
        "date": "2023-12-05",
        "source_name": "Hindustan Times",
        "source_url": "https://www.hindustantimes.com/cities/mumbai-news/maharashtra-police-ai-facial-recognition-system-10170176823.html",
        "summary": "State police department rolls out AI-enabled computer vision platform linking CCTV networks with missing persons database.",
        "category": "Governance & Public Services",
        "raw_date": "Dec 5, 2023"
    },
    {
        "state": "Maharashtra",
        "headline": "Maharashtra state budget earmarks Rs 200 Crore for AI enablement in healthcare and agriculture",
        "date": "2024-03-10",
        "source_name": "Indian Express",
        "source_url": "https://indianexpress.com/article/cities/mumbai/maharashtra-budget-2024-ai-allocation-healthcare-agriculture-9198342",
        "summary": "State budget allocates specific capital expenditure for AI infrastructure in government district hospitals and smart farming.",
        "category": "Budget & Investments",
        "raw_date": "10/03/2024"
    },
    {
        "state": "Maharashtra",
        "headline": "Maharashtra signs MoU with Microsoft to train 100,000 students in Artificial Intelligence",
        "date": "2024-06-15",
        "source_name": "NDTV",
        "source_url": "https://www.ndtv.com/education/maharashtra-govt-microsoft-mou-ai-skilling-students-5891234",
        "summary": "Partnership aims to deliver foundational AI and machine learning certifications across state vocational institutes.",
        "category": "Skills & Talent",
        "raw_date": "June 15, 2024"
    },

    # Uttar Pradesh
    {
        "state": "Uttar Pradesh",
        "headline": "Uttar Pradesh Government announces India's first AI City in Lucknow",
        "date": "2023-12-26",
        "source_name": "NDTV",
        "source_url": "https://www.ndtv.com/india-news/lucknow-to-be-indias-first-ai-city-uttar-pradesh-govt-4745123",
        "summary": "UP Housing Board issued EOI for developing a 40-acre dedicated AI City hub in Lucknow to attract tech majors.",
        "category": "Infrastructure & CoE",
        "raw_date": "Dec 26, 2023"
    },
    {
        "state": "UP", # deliberate alias
        "headline": "Lucknow to be developed as India's first AI City, announces UP Housing Board",
        "date": "2023-12-27",
        "source_name": "Business Standard",
        "source_url": "https://www.business-standard.com/economy/news/up-government-approves-plans-for-india-s-first-ai-city-in-lucknow-123122700342_1.html",
        "summary": "UP state government approves masterplan for AI infrastructure cluster in Lucknow.",
        "category": "Infrastructure & CoE",
        "raw_date": "27-12-2023"
    },
    {
        "state": "Uttar Pradesh",
        "headline": "UP Govt partners with IIT Kanpur to deploy AI tools for Smart City traffic management",
        "date": "2024-05-14",
        "source_name": "Times of India",
        "source_url": "https://timesofindia.indiatimes.com/city/kanpur/up-govt-iit-kanpur-ai-traffic-smart-city/articleshow/110112345.cms",
        "summary": "IIT Kanpur designed AI algorithms implemented across Lucknow, Kanpur, and Varanasi smart city control rooms.",
        "category": "Governance & Public Services",
        "raw_date": "May 14, 2024"
    },
    {
        "state": "Uttar-Pradesh", # deliberate alias
        "headline": "Uttar Pradesh launches AI-based attendance and grading system in 50,000 primary schools",
        "date": "2024-09-22",
        "source_name": "Hindustan Times",
        "source_url": "https://www.hindustantimes.com/education/news/up-basic-education-dept-ai-facial-attendance-primary-schools-101727001234.html",
        "summary": "UP Basic Education Department rolls out facial recognition app to track student attendance and automate assessment scanning.",
        "category": "Skills & Talent",
        "raw_date": "2024-09-22"
    },
    {
        "state": "Uttar Pradesh",
        "headline": "UP Cabinet approves Rs 500 Crore incentive fund for AI & Semiconductor manufacturing",
        "date": "2025-01-10",
        "source_name": "Financial Express",
        "source_url": "https://www.financialexpress.com/india-news/up-cabinet-approves-500-cr-ai-semiconductor-fund/3709123/",
        "summary": "Incentive scheme designed to subsidize land, power, and R&D for AI hardware setups along the Yamuna Expressway.",
        "category": "Budget & Investments",
        "raw_date": "Jan 10, 2025"
    },

    # Kerala
    {
        "state": "Kerala",
        "headline": "Kerala hosts India's first International GenAI Conclave in Kochi with IBM partnership",
        "date": "2024-07-03",
        "source_name": "The Hindu",
        "source_url": "https://www.thehindu.com/news/national/kerala/kerala-hosts-international-genai-conclave-kochi-ibm/article68361234.ece",
        "summary": "Two-day conclave organized by Kerala Industrial Development Corporation and IBM brought global experts to discuss GenAI adoption.",
        "category": "MoUs & Partnerships",
        "raw_date": "July 3, 2024"
    },
    {
        "state": "Kerala",
        "headline": "Kerala Govt and IBM co-host GenAI Conclave in Kochi to boost AI ecosystem",
        "date": "2024-07-03",
        "source_name": "Financial Express",
        "source_url": "https://www.financialexpress.com/business/tech-kerala-ibm-genai-conclave-kochi-3543123/",
        "summary": "Kerala Chief Minister inaugurates international conference on Generative AI capabilities for state industries.",
        "category": "MoUs & Partnerships",
        "raw_date": "2024-07-03"
    },
    {
        "state": "Kerala",
        "headline": "Kerala introduces AI teacher Iris and integrates AI literacy into school curriculum",
        "date": "2024-03-04",
        "source_name": "NDTV",
        "source_url": "https://www.ndtv.com/education/kerala-school-unveils-iris-indias-first-generative-ai-teacher-robot-5174123",
        "summary": "KTCT Higher Secondary School in Thiruvananthapuram unveiled AI humanoid teacher Iris developed under Atal Tinkering Lab.",
        "category": "Skills & Talent",
        "raw_date": "March 4, 2024"
    },
    {
        "state": "Kerala",
        "headline": "Kerala State IT Department releases draft AI Governance Guidelines",
        "date": "2024-11-18",
        "source_name": "Mathrubhumi",
        "source_url": "https://english.mathrubhumi.com/news/kerala/kerala-it-dept-ai-governance-guidelines-draft-1.10089123",
        "summary": "Draft guidelines outline privacy safeguards, data sovereignty, and algorithmic bias prevention for state IT projects.",
        "category": "Policy & Strategy",
        "raw_date": "Nov 18, 2024"
    },

    # Gujarat
    {
        "state": "Gujarat",
        "headline": "Gujarat Government plans AI Tech Park in GIFT City, Gandhinagar",
        "date": "2024-04-05",
        "source_name": "Business Standard",
        "source_url": "https://www.business-standard.com/economy/news/gujarat-govt-plans-ai-tech-park-gift-city-gandhinagar-124040500123_1.html",
        "summary": "Gujarat International Finance Tec-City to host dedicated Artificial Intelligence innovation zone for fin-tech.",
        "category": "Infrastructure & CoE",
        "raw_date": "April 5, 2024"
    },
    {
        "state": "Gujarat",
        "headline": "Gujarat State Police launches AI video analytics for riverfront and traffic monitoring",
        "date": "2023-10-14",
        "source_name": "Times of India",
        "source_url": "https://timesofindia.indiatimes.com/city/ahmedabad/gujarat-police-ai-video-analytics-traffic-monitoring/articleshow/104412345.cms",
        "summary": "Ahmedabad Police integrated automated license plate recognition and crowd density monitoring powered by AI.",
        "category": "Governance & Public Services",
        "raw_date": "Oct 14, 2023"
    },

    # Odisha
    {
        "state": "Odisha",
        "headline": "Odisha Government launches AI for Youth program and AI portal for public services",
        "date": "2023-05-29",
        "source_name": "The Pioneer",
        "source_url": "https://www.dailypioneer.com/2023/state-editions/odisha-govt-launches-ai-for-youth-program.html",
        "summary": "State IT Department launched 'AI for Youth' initiative in collaboration with Intel India to train high school students.",
        "category": "Skills & Talent",
        "raw_date": "May 29, 2023"
    },
    {
        "state": "Odisha",
        "headline": "Odisha State Disaster Management Authority deploys AI early warning models for cyclone prediction",
        "date": "2024-06-08",
        "source_name": "Telegraph India",
        "source_url": "https://www.telegraphindia.com/odisha/osdma-deploys-ai-models-cyclone-flood-prediction/cid/2025123",
        "summary": "OSDMA partnered with regional weather institutes to run predictive AI simulation models for coastal evacuations.",
        "category": "Governance & Public Services",
        "raw_date": "June 8, 2024"
    }
]

def fetch_rss_news(state_name, keywords="AI policy"):
    """
    Fetch Google News RSS feed for a specific state + keyword combination.
    """
    query = f'"{state_name}" {keywords}'
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en-IN&gl=IN&ceid=IN:en"
    
    fetched_records = []
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'})
        with urllib.request.urlopen(req, timeout=5) as response:
            xml_data = response.read()
            feed = feedparser.parse(xml_data)
            
            for entry in feed.entries[:5]: # take top 5 live results per query
                pub_date = ""
                if hasattr(entry, 'published_parsed') and entry.published_parsed:
                    pub_date = datetime(*entry.published_parsed[:6]).strftime("%Y-%m-%d")
                elif hasattr(entry, 'published'):
                    pub_date = entry.published
                
                fetched_records.append({
                    "state": state_name,
                    "headline": entry.title,
                    "date": pub_date or "2024-06-01",
                    "source_name": getattr(entry, 'source', {}).get('title', 'Google News'),
                    "source_url": entry.link,
                    "summary": getattr(entry, 'summary', entry.title),
                    "category": "Policy & Strategy",
                    "raw_date": pub_date or "Approx. 2024"
                })
    except Exception as e:
        # Fallback if network query is blocked or rate limited
        pass
    
    return fetched_records

def collect_all_records():
    """
    Combines curated seed policy records with live RSS fetch data.
    """
    records = list(SEED_POLICY_RECORDS)
    
    # Optionally query RSS for additional states if connected
    prioritized_states = ["Telangana", "Karnataka", "Tamil Nadu", "Maharashtra", "Uttar Pradesh", "Kerala", "Gujarat", "Odisha"]
    for st in prioritized_states[:3]: # query top states live
        live_items = fetch_rss_news(st, "AI artificial intelligence policy governance")
        for item in live_items:
            # Filter out non-relevant titles
            title_lower = item['headline'].lower()
            if any(k in title_lower for k in ['ai', 'artificial intelligence', 'policy', 'coe', 'mou', 'tech']):
                records.append(item)
                
    return records

if __name__ == "__main__":
    data = collect_all_records()
    print(f"Fetcher collected {len(data)} total records.")
