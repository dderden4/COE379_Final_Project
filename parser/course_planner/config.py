from pathlib import Path

SEMESTER = "Spring 2027"

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = PROJECT_ROOT.parent

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"

PDF_PATH = DATA_DIR / "ECE COURSE OFFERINGS.pdf"
RAW_TEXT_PATH = PROCESSED_DIR / "ece_raw.txt"
PARSED_JSON_PATH = PROCESSED_DIR / "ece_parsed.json"
ISSUES_PATH = PROCESSED_DIR / "parse_issues.json"

OUTPUT_PATH = (
    DATA_DIR / "ut_catalog_spring2027.json"
)