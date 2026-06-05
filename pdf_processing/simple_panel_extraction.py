import cv2
import os
from pathlib import Path
import easyocr


def extract_panels_and_text(
    input_folder,
    output_folder="extracted_panels",
    min_panel_area=50000,
    language="en"
):
    """
    Extract manga panels and OCR text from each panel.

    Args:
        input_folder: Folder containing page images.
        output_folder: Output folder.
        min_panel_area: Minimum contour area to be considered a panel.
        language: OCR language ("en", "ja", etc.)
    """

    reader = easyocr.Reader([language])

    image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

    os.makedirs(output_folder, exist_ok=True)

    for image_file in sorted(Path(input_folder).iterdir()):

        if image_file.suffix.lower() not in image_extensions:
            continue

        print(f"Processing {image_file.name}")

        img = cv2.imread(str(image_file))

        if img is None:
            print(f"Failed to load {image_file}")
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        _, thresh = cv2.threshold(
            gray,
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )

        kernel = cv2.getStructuringElement(
            cv2.MORPH_RECT,
            (5, 5)
        )

        thresh = cv2.morphologyEx(
            thresh,
            cv2.MORPH_CLOSE,
            kernel
        )

        contours, _ = cv2.findContours(
            255 - thresh,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        contours = sorted(
            contours,
            key=lambda c: (
                cv2.boundingRect(c)[1],
                cv2.boundingRect(c)[0]
            )
        )

        page_folder = os.path.join(
            output_folder,
            image_file.stem
        )

        os.makedirs(page_folder, exist_ok=True)

        panel_index = 0

        for cnt in contours:

            x, y, w, h = cv2.boundingRect(cnt)

            if w * h < min_panel_area:
                continue

            panel = img[y:y+h, x:x+w]

            panel_path = os.path.join(
                page_folder,
                f"panel_{panel_index:03d}.png"
            )

            cv2.imwrite(panel_path, panel)

            # OCR
            results = reader.readtext(panel)

            extracted_text = "\n".join(
                result[1]
                for result in results
            )

            text_path = os.path.join(
                page_folder,
                f"panel_{panel_index:03d}.txt"
            )

            with open(
                text_path,
                "w",
                encoding="utf-8"
            ) as f:
                f.write(extracted_text)

            panel_index += 1

        print(f"Saved {panel_index} panels")


# Example
extract_panels_and_text(
    input_folder="pdf_processing/pages",
    output_folder="pdf_processing/panels",
    language="en"
)