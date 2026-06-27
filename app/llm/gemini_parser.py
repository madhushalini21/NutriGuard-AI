import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Initialize Gemini model
model = genai.GenerativeModel("gemini-2.5-flash")


def extract_food_information(ocr_text):
    """
    Extract structured food information from OCR text using Gemini.
    """

    prompt = f"""
You are an AI Food Label Analyzer.

Extract the following information from the OCR text.

Return ONLY valid JSON.

JSON Format:

{{
    "product_name": "",
    "ingredients": [],
    "nutrition": {{
        "energy": "",
        "protein": "",
        "carbohydrate": "",
        "fat": "",
        "sodium": ""
    }},
    "allergens": []
}}

OCR TEXT:

{ocr_text}
"""

    response = model.generate_content(prompt)

    result = response.text.strip()

    # Remove markdown formatting if Gemini returns it
    if result.startswith("```json"):
        result = result.replace("```json", "").replace("```", "").strip()
    elif result.startswith("```"):
        result = result.replace("```", "").strip()

    return json.loads(result)