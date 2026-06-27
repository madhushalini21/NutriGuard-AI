import re

STOP_WORDS = [
    "nutrition",
    "allergen",
    "contains",
    "protein",
    "fat",
    "carbohydrate",
    "sodium",
    "energy",
    "store",
    "net wt",
    "mrp"
]

def parse_ingredients(ocr_text):

    ingredients = []
    collecting = False

    for line in ocr_text:

        lower = line.lower()

        if "ingredients" in lower:

            collecting = True

            line = line.replace("INGREDIENTS:", "")
            line = line.replace("Ingredients:", "")

        elif collecting:

            if any(word in lower for word in STOP_WORDS):
                break

        if collecting:

            parts = re.split(r",|;", line)

            for item in parts:

                item = item.strip()

                if len(item) > 2:
                    ingredients.append(item)

    return ingredients