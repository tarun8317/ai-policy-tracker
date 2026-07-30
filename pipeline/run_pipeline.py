"""
run_pipeline.py
Master orchestrator script for the Indian State AI Policy data pipeline.
Executes Ingestion -> Normalization -> Deduplication -> Export.
"""

import sys
import os

# Add pipeline directory to import path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fetcher import collect_all_records
from normalizer import normalize_record
from deduplicator import deduplicate_records
from exporter import export_datasets

def run_full_pipeline():
    print("=" * 60)
    print("🚀 Running AI Policy Data Pipeline for Indian States")
    print("=" * 60)

    # Step 1: Collect Raw Records
    print("\n[1/4] Ingesting raw news and policy records...")
    raw_records = collect_all_records()
    print(f"-> Ingested {len(raw_records)} raw records.")

    # Step 2: Normalize State Names, Dates, Taxonomy
    print("\n[2/4] Normalizing state names, dates, and taxonomy...")
    normalized_records = [normalize_record(r) for r in raw_records]
    print(f"-> Normalized {len(normalized_records)} records.")

    # Step 3: Deduplicate Similar Articles
    print("\n[3/4] Running deduplication engine...")
    deduplicated_records = deduplicate_records(normalized_records)
    print(f"-> Deduplicated into {len(deduplicated_records)} canonical policy records.")
    
    total_sources = sum(r.get("collapsed_sources_count", 1) for r in deduplicated_records)
    print(f"-> Collapsed {total_sources} article reports into {len(deduplicated_records)} unique policy events.")

    # Step 4: Export Datasets (CSV, XLSX, JSON)
    print("\n[4/4] Exporting dataset artifacts...")
    target_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    summary = export_datasets(deduplicated_records, output_dir=target_dir)

    print("\n" + "=" * 60)
    print(f"✅ Pipeline Completed Successfully!")
    print(f"-> CSV Dataset: {summary['csv']}")
    print(f"-> XLSX Dataset: {summary['xlsx']}")
    print(f"-> JSON Dataset: {summary['json']}")
    print(f"-> Total Clean Canonical Records: {summary['count']}")
    print("=" * 60)

if __name__ == "__main__":
    run_full_pipeline()
