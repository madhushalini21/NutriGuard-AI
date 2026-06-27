def parse_allergens(ocr_text):

    allergens = []

    for line in ocr_text:

        lower = line.lower()

        if "contains" in lower:
            allergens.append(line)

        elif "may contain" in lower:
            allergens.append(line)

    return allergens