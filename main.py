import streamlit as st
from pypdf import PdfReader
from google import genai
from google.genai import types
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY was not found.")
    st.stop()

client = genai.Client(api_key=api_key)

chat = client.chats.create(
    model="gemini-flash-latest",
    config=types.GenerateContentConfig(
        temperature=0.2,
        system_instruction="""
        You are an expert summarizer.

        Always:
        - Write in simple English.
        - Use exactly 3 bullet points.
        - Keep summaries under 60 words.
        - Be friendly.
        """
    )
)
st.title("📄 AI PDF Summarizer")

st.write("Upload a PDF and Gemini will summarize it.")
col1, col2 = st.columns(2)

with col1:
    st.subheader("📁 Upload PDF")
    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

with col2:
    st.subheader("📋 File Information")

    if uploaded_file is not None:
        st.write("Filename:", uploaded_file.name)
        st.write("Type:", uploaded_file.type)
        st.write("Size:", uploaded_file.size, "bytes")
    else:
        st.write("No file uploaded yet.")
st.divider()

st.subheader("Summary")        
if uploaded_file is not None:

    st.success("PDF uploaded successfully!")

    st.write("Filename:", uploaded_file.name)

    try:

        with st.spinner("Reading PDF..."):

            reader = PdfReader(uploaded_file)

            text = ""

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

        if not text.strip():
            st.warning("No extractable text was found in this PDF.")
            st.stop()

        st.success("PDF text extracted successfully!")

        with st.spinner("AI is thinking..."):

            response = chat.send_message(
                f"""
                Summarize the following PDF:

                {text}
                """
            )

        st.subheader("Summary")

        st.write(response.text)

    except Exception as e:

        st.error(f"Something went wrong: {e}")