import streamlit as st
import requests
from PIL import Image

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="NutriGuard AI",
    page_icon="🥗",
    layout="wide"
)

# -----------------------------
# Title
# -----------------------------
st.title("🥗 NutriGuard AI")
st.subheader("AI Powered Food Ingredient & Nutrition Analyzer")

st.markdown("---")

# -----------------------------
# Upload Image
# -----------------------------
uploaded_file = st.file_uploader(
    "Upload a Food Image",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.image(image, caption="Uploaded Image", use_container_width=True)

    with col2:

        if st.button("🔍 Analyze Food"):

            with st.spinner("Analyzing image..."):

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                }

                try:

                    response = requests.post(
                        "http://127.0.0.1:8000/ocr/extract",
                        files=files
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.success("Analysis Completed!")

                        st.markdown("---")

                        gemini = data["gemini_output"]

                        # -----------------------------
                        # Product Name
                        # -----------------------------
                        st.header("📦 Product")

                        product = gemini.get("product_name", "Unknown")

                        st.write(product)

                        # -----------------------------
                        # Ingredients
                        # -----------------------------
                        st.header("🧂 Ingredients")

                        ingredients = gemini.get("ingredients", [])

                        if ingredients:
                            for item in ingredients:
                                st.write("✅", item)
                        else:
                            st.info("No ingredients found.")

                        # -----------------------------
                        # Nutrition
                        # -----------------------------
                        st.header("🥗 Nutrition")

                        nutrition = gemini.get("nutrition", {})

                        if nutrition:
                            st.json(nutrition)
                        else:
                            st.info("No nutrition information.")

                        # -----------------------------
                        # Allergens
                        # -----------------------------
                        st.header("⚠ Allergens")

                        allergens = gemini.get("allergens", [])

                        if allergens:
                            for item in allergens:
                                st.warning(item)
                        else:
                            st.success("No allergens detected.")

                        # -----------------------------
                        # OCR Text (Expandable)
                        # -----------------------------
                        with st.expander("View OCR Text"):

                            for line in data["ocr_text"]:
                                st.write(line)

                    else:

                        st.error(f"Backend Error : {response.status_code}")

                        st.write(response.text)

                except Exception as e:

                    st.error("Cannot connect to FastAPI server.")

                    st.exception(e)