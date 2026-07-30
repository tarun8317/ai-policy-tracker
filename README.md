# India AI Policy Activity Monitor & Data Pipeline

A pipeline and interactive dashboard that collects, normalizes, deduplicates, and presents AI-related policy activities across Indian states.

![Dashboard Preview](https://img.shields.io/badge/Status-Active-emerald?style=for-the-badge)
![Python Version](https://img.shields.io/badge/Python-3.12+-blue?style=for-the-badge&logo=python)
![Web Tech](https://img.shields.io/badge/Frontend-Vanilla_JS_|_CSS3-purple?style=for-the-badge&logo=javascript)

---

## 🌟 Key Features

- **Automated Data Pipeline**:
  - **Fetcher (`pipeline/fetcher.py`)**: Collects RSS feeds and state AI policy announcements.
  - **Normalizer (`pipeline/normalizer.py`)**: Standardizes state aliases (`UP` &rarr; `Uttar Pradesh`, `TS` &rarr; `Telangana`), normalizes dates to ISO `YYYY-MM-DD` with precision tags (`exact`, `month`, `year`), and classifies items into clean taxonomy categories.
  - **Deduplication Engine (`pipeline/deduplicator.py`)**: Groups redundant articles reporting on the same event using fuzzy title similarity (`rapidfuzz`) and date windows. Collapses duplicates into canonical records while preserving secondary outlet links.
  - **Multi-Format Exporter (`pipeline/exporter.py`)**: Exports structured data into clean **CSV**, **XLSX**, and **JSON** formats.
- **Interactive Web Dashboard**:
  - Glassmorphism dark-theme dashboard with responsive layout.
  - State and Taxonomy filter pills with real-time record counts.
  - Instant full-text search across headlines, summaries, states, and sources.
  - Interactive **Collapsed Sources Drawer** to inspect deduplicated media outlets.
  - Dual view modes: Visual Cards View & Flat Dataset Table View.
  - Direct CSV, XLSX, and JSON download links.
- **Detailed Rationale Document**: Read [RATIONALE_NOTE.md](RATIONALE_NOTE.md) for state prioritization framework, taxonomy boundaries, deduplication logic, and data source selections.

---

## 📁 Repository Structure

```
safl/
├── data/
│   ├── ai_policy_indian_states.csv      # Clean CSV dataset
│   ├── ai_policy_indian_states.xlsx     # Formatted Excel dataset
│   └── ai_policy_indian_states.json     # JSON dataset for web app
├── pipeline/
│   ├── fetcher.py                       # Data ingestion & RSS fetcher
│   ├── normalizer.py                    # State, date, & taxonomy normalizer
│   ├── deduplicator.py                  # Headline fuzzy deduplication engine
│   ├── exporter.py                      # CSV, XLSX, JSON dataset exporter
│   └── run_pipeline.py                  # Master pipeline runner
├── index.html                           # Main web dashboard layout
├── styles.css                           # Glassmorphism design system & styles
├── app.js                               # Reactive frontend application logic
├── README.md                            # Project documentation
├── RATIONALE_NOTE.md                    # 1-page methodology & rationale note
└── .gitignore                           # Git ignore rules
```

---

## 📊 Dataset Schema

| Field Name | Type | Description | Example |
| :--- | :--- | :--- | :--- |
| `record_id` | String | Unique identifier | `IN_AIPOL_001` |
| `state` | String | Standardized Indian state name | `Telangana` |
| `headline` | String | Article/Announcement title | `Telangana launches 200-acre AI City near Hyderabad` |
| `date` | String | ISO 8601 formatted date | `2024-09-05` |
| `date_precision` | String | Date precision tag | `exact`, `month`, `year` |
| `category` | String | Standardized taxonomy classification | `Infrastructure & CoE` |
| `source_name` | String | Primary news outlet or official portal | `The Hindu` |
| `source_url` | String | Link to original news/announcement | `https://www.thehindu.com/...` |
| `summary` | String | One-line concise summary | `Telangana Chief Minister announced 200 acres...` |
| `collapsed_sources_count` | Integer | Number of news outlets reporting this event | `2` |
| `other_sources` | Array/Obj | List of secondary outlets reporting the event | `[{"source_name": "TechCircle", ...}]` |
| `dedup_group_id` | String | Deduplication cluster ID | `GRP_TELANGANA_001` |

---

## 🏷️ Taxonomy Categories

1. **Policy & Strategy**: State AI policies, missions, strategy roadmaps, task forces.
2. **Governance & Public Services**: AI deployed in healthcare, agriculture, policing, e-governance, traffic management.
3. **Infrastructure & CoE**: AI Cities, data centers, Centres of Excellence, deep-tech parks.
4. **MoUs & Partnerships**: State agreements with tech majors (Google, Microsoft, Meta, IBM) and universities (IITs, IISc).
5. **Budget & Investments**: State budget allocations, subsidies, startup funds.
6. **Skills & Talent**: AI skilling programs, school curriculum integration, teacher robotics.
7. **Ethics & Governance**: Safe AI frameworks, algorithmic audits, privacy guidelines.

---

## 🚀 Quickstart & Pipeline Execution

### 1. Prerequisites
- Python 3.10+
- Git

### 2. Setup & Virtual Environment
```bash
git clone <repo-url>
cd safl

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required dependencies
pip install feedparser pandas openpyxl requests beautifulsoup4 rapidfuzz
```

### 3. Running the Data Pipeline
Execute the master pipeline to re-fetch, normalize, deduplicate, and regenerate all dataset files:
```bash
python pipeline/run_pipeline.py
```
Outputs will be saved in `data/ai_policy_indian_states.csv`, `data/ai_policy_indian_states.xlsx`, and `data/ai_policy_indian_states.json`.

### 4. Running the Dashboard Web Application
Serve the web dashboard locally using Python's built-in HTTP server:
```bash
python3 -m http.server 8080
```
Open your browser and navigate to: **`http://localhost:8080`**

---

## 🌐 Free Hosting & Deployment Guide

This dashboard is a static web application and can be hosted for free on any platform:

### Deploying to Netlify / Vercel:
1. Connect your Git repository to **Netlify** or **Vercel**.
2. Set Build Command: *(Leave blank)*
3. Set Publish Directory: `./` (Root directory containing `index.html`)

### Deploying to GitHub Pages:
1. Go to Repository Settings &rarr; Pages.
2. Set Source to `main` / `master` branch.
3. Save to publish your live webpage!

---

## 📄 Documentation & Rationale
For a full walk-through of state prioritization, deduplication thresholds, date normalization, and architectural decisions, see [RATIONALE_NOTE.md](RATIONALE_NOTE.md).

## website live link: http://[::]:8000/ 
