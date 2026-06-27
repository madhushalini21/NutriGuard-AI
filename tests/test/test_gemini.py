from app.llm.gemini_parser import extract_food_information

ocr_text = """
INGREDIENTS:
Refined Wheat Flour (Maida), Sugar,
Palmolein,
Cocoa Solids,
Invert Syrup,
Raising Agents,
Iodised Salt,
Soy Lecithin,
Vanillin

Protein 4.9 g
Fat 20.6 g
Sodium 380 mg

Contains Wheat
Contains Soy
May Contain Milk
"""

result = extract_food_information(ocr_text)

print(result)