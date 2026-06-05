import cv2
import os
from pathlib import Path


def extract_panels_from_folder(
    input_folder,
    output_folder="panels",
    min_panel_area=50000
):
    """
    Extract manga/comic panels from all images in a folder.

    Args:
        input_folder (str): Folder containing manga pages.
        output_folder (str): Folder where extracted panels will be saved.
        min_panel_area (int): Minimum contour area to consider a panel.
    """

    os.makedirs(output_folder, exist_ok=True)

    image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

    for image_file in sorted(Path(input_folder).iterdir()):

        if image_file.suffix.lower() not in image_extensions:
            continue

        print(f"Processing {image_file.name}")

        img = cv2.imread(str(image_file))

        if img is None:
            print(f"Could not read {image_file.name}")
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        _, thresh = cv2.threshold(
            gray,
            220,
            255,
            cv2.THRESH_BINARY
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

        page_output = os.path.join(
            output_folder,
            image_file.stem
        )

        os.makedirs(page_output, exist_ok=True)

        panel_index = 0

        for cnt in contours:

            x, y, w, h = cv2.boundingRect(cnt)

            if w * h < min_panel_area:
                continue

            panel = img[y:y+h, x:x+w]

            panel_path = os.path.join(
                page_output,
                f"panel_{panel_index:03d}.png"
            )

            cv2.imwrite(panel_path, panel)

            panel_index += 1

        print(f"Saved {panel_index} panels from {image_file.name}")


# Example usage
extract_panels_from_folder(
    input_folder="pdf_processing/pages",
    output_folder="pdf_processing/panels"
)