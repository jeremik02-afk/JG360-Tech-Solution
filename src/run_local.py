"""Run NovaPay ETL locally without connecting to MongoDB."""
from pathlib import Path
import pandas as pd
from src.cleaning import run_cleaning_pipeline
from src.transformation import run_transformation_pipeline
from src.analysis import run_analysis_pipeline
from src.quality.validator import validate_dataframe
from src.quality.report import build_quality_report, save_quality_report

def main():
    Path("output").mkdir(exist_ok=True)
    data = pd.read_csv("data/transacciones_novapay.csv")
    clean = run_transformation_pipeline(run_cleaning_pipeline(data))
    report = build_quality_report(validate_dataframe(clean), "NovaPay synthetic transactions")
    save_quality_report(report, "output/quality_report.json")
    if report["pipeline_status"] != "PASS":
        raise ValueError("Data quality gate failed; see output/quality_report.json")
    clean.to_csv("output/clean_transactions.csv", index=False)
    run_analysis_pipeline(clean)

if __name__ == "__main__":
    main()
