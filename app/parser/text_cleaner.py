import re

def clean_text(ocr_text):
    cleaned = []

    for line in ocr_text:
        line = line.strip()

        if line:
            line = re.sub(r"\s+", " ", line)
            cleaned.append(line)

    return cleaned