"""
deduplicator.py
Deduplication engine that identifies duplicate news articles reporting on the same state AI policy event.
Collapses duplicates into a canonical record while preserving secondary sources and URLs.
"""

from rapidfuzz import fuzz
from datetime import datetime
import re

def parse_iso_date(date_str):
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except:
        return datetime(2024, 1, 1)

def extract_core_keywords(title):
    """
    Extracts essential words for title comparison, excluding common stop words.
    """
    stopwords = {"in", "to", "the", "a", "an", "and", "or", "for", "with", "on", "at", "by", "from", "as", "of", "is", "be", "has", "have"}
    words = re.findall(r'\b[a-z0-9]+\b', title.lower())
    return {w for w in words if w not in stopwords}

def is_duplicate(rec1, rec2, similarity_threshold=65.0, date_window_days=14):
    """
    Evaluates if rec1 and rec2 report on the same core announcement based on:
    1. Same normalized state.
    2. Fuzzy headline token set ratio similarity.
    3. Publication date proximity.
    """
    # Rule 1: States must match
    if rec1['state'] != rec2['state']:
        return False
        
    # Rule 2: Headline similarity check
    title1 = rec1['headline']
    title2 = rec2['headline']
    
    token_set_sim = fuzz.token_set_ratio(title1.lower(), title2.lower())
    token_sort_sim = fuzz.token_sort_ratio(title1.lower(), title2.lower())
    headline_sim = max(token_set_sim, token_sort_sim)
    
    # Rule 3: Date proximity check
    d1 = parse_iso_date(rec1['date'])
    d2 = parse_iso_date(rec2['date'])
    days_diff = abs((d1 - d2).days)
    
    # Core keyword overlap
    kw1 = extract_core_keywords(title1)
    kw2 = extract_core_keywords(title2)
    common_kws = kw1.intersection(kw2)
    
    # High confidence match criteria
    if headline_sim >= 80 and days_diff <= date_window_days:
        return True
        
    if headline_sim >= 65 and len(common_kws) >= 3 and days_diff <= 7:
        return True

    return False

def deduplicate_records(records):
    """
    Clusters records into deduplicated groups and selects canonical records.
    """
    clusters = []
    
    for rec in records:
        matched_cluster = None
        for cluster in clusters:
            # Check against the canonical item of the cluster
            canonical = cluster[0]
            if is_duplicate(canonical, rec):
                matched_cluster = cluster
                break
                
        if matched_cluster:
            matched_cluster.append(rec)
        else:
            clusters.append([rec])
            
    deduplicated_results = []
    
    for idx, cluster in enumerate(clusters, start=1):
        # Sort cluster items by headline length / detail
        sorted_cluster = sorted(cluster, key=lambda r: (len(r['headline']) + len(r['summary'])), reverse=True)
        canonical = sorted_cluster[0].copy()
        
        group_id = f"GRP_{canonical['state'].upper().replace(' ', '')}_{idx:03d}"
        canonical['dedup_group_id'] = group_id
        canonical['collapsed_sources_count'] = len(cluster)
        
        # Aggregate all sources
        all_sources = []
        seen_urls = set()
        
        for item in cluster:
            url = item.get('source_url', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append({
                    "source_name": item.get('source_name', 'News Outlet'),
                    "source_url": url,
                    "headline": item.get('headline', ''),
                    "date": item.get('date', '')
                })
                
        canonical['primary_source'] = canonical['source_name']
        canonical['other_sources'] = all_sources
        canonical['is_canonical'] = True
        
        deduplicated_results.append(canonical)
        
    return deduplicated_results

if __name__ == "__main__":
    test_recs = [
        {
            "state": "Telangana",
            "headline": "Telangana launches 200-acre AI City near Hyderabad and hosts Global AI Summit 2024",
            "date": "2024-09-05",
            "source_name": "The Hindu",
            "source_url": "http://hindu.com/1",
            "summary": "Telangana allocated 200 acres for AI City."
        },
        {
            "state": "Telangana",
            "headline": "Hyderabad to host Global AI Summit as Telangana unveils 200-acre AI Hub plans",
            "date": "2024-09-05",
            "source_name": "TechCircle",
            "source_url": "http://techcircle.com/2",
            "summary": "Telangana unveils plans for AI Hub."
        }
    ]
    deduped = deduplicate_records(test_recs)
    print(f"Original: {len(test_recs)}, Deduplicated: {len(deduped)}")
    print("Canonical collapsed count:", deduped[0]['collapsed_sources_count'])
