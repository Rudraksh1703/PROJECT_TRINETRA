# -*- coding: utf-8 -*-
"""
Chat LLM Module for Trinetra 2.0
Provides Google Gemini AI integration for chat functionality
"""

# modules/chat_llm.py

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables from multiple locations
load_dotenv()  # Load from root .env
load_dotenv("../api_keys/.env")  # Load from api_keys folder (parent directory)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")  # Correct variable name

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables.")

gemini_llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash-latest", google_api_key=GEMINI_API_KEY)

def ask_gemini(question):
    response = gemini_llm.invoke(question)
    return response.content

# For testing
if __name__ == "__main__":
    print(ask_gemini("Explain the theory of relativity in simple terms."))