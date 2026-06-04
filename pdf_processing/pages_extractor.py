import fitz
import os


def extract_pdf_pages(pdf_path, output_dir="pages", dpi=100):
    try:
        print("Starting...")

        if not os.path.exists(pdf_path):
            print(f"PDF not found: {pdf_path}")
            return

        os.makedirs(output_dir, exist_ok=True)

        print("Opening PDF...")
        pdf = fitz.open(pdf_path)

        total_pages = len(pdf)
        print(f"PDF opened successfully. Total pages: {total_pages}")

        for page_num in range(total_pages):
            print(f"Processing page {page_num + 1}/{total_pages}")

            page = pdf.load_page(page_num)

            # Lower DPI first to avoid huge memory usage
            pix = page.get_pixmap(dpi=dpi)

            output_path = os.path.join(
                output_dir,
                f"page_{page_num + 1:03d}.png"
            )

            pix.save(output_path)

            print(f"Saved: {output_path}")

        pdf.close()
        print("Done!")

    except Exception as e:
        print("ERROR:")
        print(e)


if __name__ == "__main__":
    extract_pdf_pages(
        pdf_path=r"pdf_processing/test_pdf/Demon Slayer vol1.pdf",
        output_dir=r"pdf_processing/pages",
        dpi=100
    )