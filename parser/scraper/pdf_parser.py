
from pathlib import Path

import pdfplumber


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PDF_PATH = (
    PROJECT_ROOT / "data/ECE COURSE OFFERINGS.pdf"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "data/processed/ece_raw.txt"
)


def extract_pdf_text(pdf_path: Path) -> str:
    """Extract text from a two-column course offerings PDF."""

    extracted_text = []

    with pdfplumber.open(pdf_path) as pdf:

        for page_number, page in enumerate(
            pdf.pages,
            start=1
        ):

            print(f"Processing page {page_number}")

            width = page.width
            height = page.height

            midpoint = width / 2

            # Extract left column
            left_column = page.crop(
                (0, 0, midpoint, height)
            )

            # Extract right column
            right_column = page.crop(
                (midpoint, 0, width, height)
            )

            left_text = left_column.extract_text() or ""
            right_text = right_column.extract_text() or ""

            extracted_text.append(left_text)
            extracted_text.append(right_text)

    return "\n".join(extracted_text)


def save_text(text: str, output_path: Path):
    """Save extracted text to a file."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        text,
        encoding="utf-8"
    )

    print(f"\nSaved extracted text to:")
    print(output_path)

def main():

    if not PDF_PATH.exists():

        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    text = extract_pdf_text(PDF_PATH)

    save_text(text, OUTPUT_PATH)

    print("\nEXTRACTED TEXT PREVIEW")
    print("-" * 50)

    print(text[:3000])


if __name__ == "__main__":
    main()
