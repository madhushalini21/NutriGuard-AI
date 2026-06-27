import re

def parse_nutrition(ocr_text):

    nutrition = {}

    for line in ocr_text:

        lower = line.lower()

        if "energy" in lower:

            m = re.search(r'(\d+(\.\d+)?)\s*kcal', lower)

            if m:
                nutrition["energy"] = m.group(1) + " kcal"

        elif "protein" in lower:

            m = re.search(r'protein\s*(\d+(\.\d+)?)', lower)

            if m:
                nutrition["protein"] = m.group(1) + " g"

        elif "fat" in lower:

            m = re.search(r'fat\s*(\d+(\.\d+)?)', lower)

            if m:
                nutrition["fat"] = m.group(1) + " g"

        elif "carbohydrate" in lower:

            m = re.search(r'carbohydrate\s*(\d+(\.\d+)?)', lower)

            if m:
                nutrition["carbohydrate"] = m.group(1) + " g"

        elif "sodium" in lower:

            m = re.search(r'sodium\s*(\d+(\.\d+)?)', lower)

            if m:
                nutrition["sodium"] = m.group(1) + " mg"

    return nutrition