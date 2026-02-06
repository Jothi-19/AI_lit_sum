import streamlit as st
import requests
from bs4 import BeautifulSoup
from groq import Groq
from dotenv import load_dotenv
import os

# ---------- LOAD ENV ----------
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="Website Summary Generator",
    page_icon="🌐",
    layout="centered"
)

st.title("🌐 Website Summary Generator")
st.write("Enter a website URL and get a concise AI-generated summary.")

# ---------- INPUTS ----------
url = st.text_input("Website URL", placeholder="https://example.com")
word_limit = st.number_input("Word Count", min_value=10, max_value=500, value=100)

generate = st.button("Generate Summary")

# ---------- SUMMARY LOGIC ----------
if generate:
    if not url:
        st.error("Please enter a website URL")
        st.stop()

    if not api_key:
        st.error("GROQ_API_KEY not found in .env file")
        st.stop()

    try:
        with st.spinner("Fetching website content..."):
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            # Remove scripts & styles
            for tag in soup(["script", "style"]):
                tag.decompose()

            text = " ".join(soup.stripped_strings)

        if not text:
            st.error("No readable content found on the website")
            st.stop()

        with st.spinner("Generating summary using AI..."):
            client = Groq(api_key=api_key)

            prompt = f"""
            Summarize the following website content in {word_limit} words.

            {text[:6000]}
            """

            result = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )

            summary_text = result.choices[0].message.content.strip()

        # ---------- OUTPUT ----------
        st.success("Summary Generated!")
        st.subheader("📄 Summary")
        st.write(summary_text)

    except Exception as e:
        st.error(f"Error: {e}")