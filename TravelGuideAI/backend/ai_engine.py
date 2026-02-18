from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

MODEL_NAME = "google/flan-t5-base"

# Load model & tokenizer once (important for Streamlit performance)
import streamlit as st

@st.cache_resource
def load_model():
    return (
        AutoTokenizer.from_pretrained(MODEL_NAME),
        AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
    )

def generate_itinerary(destination, days, interests, budget):
    interests_text = ", ".join(interests)

    prompt = f"""
You are a friendly and professional travel guide.

Create a {days}-day travel itinerary for {destination}.

Traveler preferences:
- Interests: {interests_text}
- Budget: {budget}

For each day include:
- Morning activities
- Afternoon activities
- Evening activities
- Local food recommendations
- Travel tips

Format clearly with headings for each day.
"""

    tokenizer, model = load_model()
    
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)

    outputs = model.generate(
        **inputs,
        max_length=600,
        temperature=0.8,
        do_sample=True
    )

    itinerary = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return itinerary

if __name__ == "__main__":
    print("Testing generate_itinerary...")
    result = generate_itinerary("Goa", 3, ["Beaches", "Party"], "Medium")
    print("\nGenerated Itinerary:")
    print(result)
