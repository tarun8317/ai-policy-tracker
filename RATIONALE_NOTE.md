# Rationale Note: AI Policy Activity Across Indian States

## Executive Summary & Core Objective
This project establishes an automated pipeline and interactive monitoring dashboard to track, normalize, deduplicate, and visualize AI-related policy activities across Indian states. 

---

## 1. Defining "AI Policy Activity" (Drawing the Line)
To maintain high signal-to-noise ratio in the dataset, policy activities were categorized under strict inclusion and exclusion criteria:

### Included Criteria:
- **State AI Missions & Frameworks**: Explicit state government policy releases, AI mission launches, and strategic roadmaps (e.g., Telangana AI Mission, Karnataka Draft AI Policy 2024-2029, Tamil Nadu Safe & Ethical AI Policy).
- **Institutional Infrastructure & CoEs**: Dedicated state-backed AI hubs, AI cities, data parks, or Centres of Excellence (e.g., Lucknow AI City, Bengaluru GenAI CoE, Mumbai C4IR).
- **Public Governance Deployments**: Operational deployment of AI models by state government departments (e.g., facial recognition by Maharashtra Police, AI satellite crop monitoring by Tamil Nadu Agriculture Dept, rural PHC diagnostic AI in Telangana).
- **Strategic MoUs & Industry Partnerships**: Official agreements between state IT departments and tech majors or academic institutions (e.g., Telangana-Google/Meta MoUs, Kerala-IBM GenAI Conclave, Karnataka-IISc research tie-up).
- **State Budget & Incentives**: Dedicated fiscal allocations or incentive schemes for AI/deep-tech (e.g., UP Rs 500 Cr incentive fund).
- **Educational & Talent Initiatives**: State-level AI literacy integration into school curricula and large-scale youth skilling programs (e.g., Kerala AI teacher 'Iris', UP school attendance apps).

### Excluded Criteria:
- Central/Union Government announcements lacking explicit state implementation details.
- Purely private commercial AI product launches without state partnership or public procurement.
- Generic IT/software investments that do not explicitly incorporate Artificial Intelligence or Machine Learning components.

---

## 2. State Selection & Prioritization Strategy
Rather than sparsely covering all 28 states, this dataset prioritizes **8 key states** that represent India's primary tech hubs and early adopters of state-level AI governance:
1. **Telangana**: Frontrunner in dedicated AI infrastructure (200-acre AI City, T-AIM, Global AI Summit 2024).
2. **Karnataka**: The IT capital leading in draft state AI policy, research CoEs (IISc), and GenAI budget allocations.
3. **Tamil Nadu**: Pioneer in early ethical AI framework formulation and e-governance chatbot deployments (TNeGA).
4. **Maharashtra**: Leader in public-private AI policy prototyping in collaboration with WEF (C4IR) and police vision AI.
5. **Uttar Pradesh**: Strategic pioneer in state AI cluster development (India's first AI City in Lucknow) and smart city AI.
6. **Kerala**: Innovator in public GenAI conclaves (IBM partnership) and school curriculum AI integration.
7. **Gujarat**: Fin-tech AI hub development in GIFT City and riverfront surveillance analytics.
8. **Odisha**: Active coastal state leveraging AI for disaster management (OSDMA cyclone modeling) and youth skilling.

---

## 3. Data Sourcing & Scraping Methodology
- **Google News RSS Feeds**: Automated RSS parsing targeting structured query matrices combining state names (`"Telangana"`, `"Karnataka"`, etc.) with policy keywords (`"AI policy"`, `"artificial intelligence governance"`, `"MoU"`, `"Centre of Excellence"`).
- **Curated Policy Seed Archive**: Integrated verified historical state policy milestones (2023–2026) to guarantee baseline historical integrity across key legislative releases.
- **Resilience & Fallbacks**: The pipeline handles news API paywalls and rate limits by gracefully falling back to structured RSS feed parsers and canonical seed records.

---

## 4. Normalization & Deduplication Framework

### Normalization Mechanics:
- **State Name Standardizer**: Maps multi-variant aliases (`"UP"`, `"UTTAR-PRADESH"`, `"LUCKNOW"` &rarr; `"Uttar Pradesh"`; `"TS"`, `"TELANGANA STATE"` &rarr; `"Telangana"`; `"TN"` &rarr; `"Tamil Nadu"`) to canonical state titles.
- **ISO Date Standardizer**: Standardizes raw date strings into ISO 8601 (`YYYY-MM-DD`). Approximate dates (e.g., `"Sept 2024"`, `"March 2025"`) are parsed with explicit precision flags (`exact`, `month`, `year`) to avoid false precision.

### Deduplication Engine:
- **Problem**: A single state announcement (e.g. Telangana AI City or Karnataka Draft AI Policy) is typically reported by 5–10 news outlets (*The Hindu, Business Standard, TechCircle, NDTV*).
- **Solution**: Implements fuzzy title similarity clustering using `rapidfuzz` token set ratio matching (&ge; 80% similarity threshold), coupled with exact state matching and a 14-day publication window.
- **Output**: Collapses redundant articles into a single **Canonical Record** while preserving all secondary outlet source URLs in a collapsed sources array (`other_sources`) for complete auditability.

---

## 5. Data Presentation & Dashboard Rationale
- **Design Aesthetic**: Premium glassmorphism dark theme built with HTML5, CSS3 tokens, and vanilla JavaScript.
- **Dual View Modes**:
  - **Cards View**: Visual policy cards with color-coded taxonomy badges, state tags, publication dates, and an interactive **"N Sources Collapsed" Drawer** to view all secondary article links.
  - **Dataset Table View**: Spreadsheet-like flat table view for power users and academic reviewers.
- **Multi-dimensional Filtering**: Real-time text search, state filter pills, taxonomy filter badges, and date/coverage sorting.
- **Export Utility**: One-click download buttons for **CSV**, **XLSX**, and **JSON** datasets directly from the interface.

---

## 6. Assumptions & Known Limitations
1. **Language Scope**: Sourcing is currently focused on English-language news outlets and state portals. Regional language press releases (e.g., Hindi, Telugu, Kannada, Tamil daily newspapers) could be integrated in future pipeline iterations.
2. **Implementation vs. Announcement Gap**: Dataset records official state policy announcements; actual ground-level deployment completion timelines may vary and are logged as reported.
