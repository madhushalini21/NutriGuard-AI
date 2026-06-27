import re

def merge_lines(lines):
    """
    Merge OCR lines that belong together.
    """

    merged = []
    i = 0

    while i < len(lines):

        current = lines[i].strip()

        if i + 1 < len(lines):

            nxt = lines[i + 1].strip()

            # Merge nutrition values
            if re.match(r'^\d+(\.\d+)?\s*(g|mg|kcal)$', nxt.lower()):
                current = current + " " + nxt
                i += 1

            # Merge split words like:
            # Invert
            # Syrup
            elif (
                len(current.split()) == 1
                and len(nxt.split()) <= 3
                and nxt[0].isupper()
            ):
                current = current + " " + nxt
                i += 1

        merged.append(current)
        i += 1

    return merged