# -*- coding: utf-8 -*-
"""
PDF Knowledge Module for Trinetra 2.0
Features:
- Ingest all PDFs from Trinetra_Local_Learning/PDFs/
- Build a vector database for semantic search
- Answer questions using only PDF content
- Support detailed and short (30-second) answers
- answer_from_pdfs(query, detail_level='auto')
"""

import os
import glob
import pickle
from typing import List, Dict, Optional
from datetime import datetime

import PyPDF2
from sentence_transformers import SentenceTransformer, util
import numpy as np
from transformers import pipeline

PDF_FOLDER = os.path.join("Trinetra_Local_Learning", "PDFs")
VECTOR_DB_PATH = os.path.join(PDF_FOLDER, "pdf_vector_db.pkl")
MODEL_NAME = "all-MiniLM-L6-v2"

class PDFKnowledgeBase:
    def __init__(self, pdf_folder=PDF_FOLDER, vector_db_path=VECTOR_DB_PATH, model_name=MODEL_NAME):
        self.pdf_folder = pdf_folder
        self.vector_db_path = vector_db_path
        self.model = SentenceTransformer(model_name)
        self.chunks = []  # List[Dict]: {text, source, page, embedding}
        self.embeddings = None
        self.load_or_build_vector_db()

    def load_or_build_vector_db(self):
        if os.path.exists(self.vector_db_path):
            try:
                with open(self.vector_db_path, 'rb') as f:
                    data = pickle.load(f)
                self.chunks = data['chunks']
                self.embeddings = np.array([c['embedding'] for c in self.chunks])
                print(f"[PDF KB] Loaded vector DB with {len(self.chunks)} chunks.")
                return
            except Exception as e:
                print(f"[PDF KB] Error loading vector DB: {e}")
        self.build_vector_db()

    def build_vector_db(self):
        print(f"[PDF KB] Building vector DB from PDFs in {self.pdf_folder}...")
        self.chunks = []
        pdf_files = glob.glob(os.path.join(self.pdf_folder, '*.pdf'))
        for pdf_path in pdf_files:
            self.extract_pdf_chunks(pdf_path)
        # Compute embeddings
        texts = [c['text'] for c in self.chunks]
        if texts:
            self.embeddings = self.model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
            for i, emb in enumerate(self.embeddings):
                self.chunks[i]['embedding'] = emb
        else:
            self.embeddings = np.array([])
        # Save
        with open(self.vector_db_path, 'wb') as f:
            pickle.dump({'chunks': self.chunks}, f)
        print(f"[PDF KB] Vector DB built with {len(self.chunks)} chunks.")

    def extract_pdf_chunks(self, pdf_path, chunk_size=500):
        try:
            reader = PyPDF2.PdfReader(pdf_path)
            text = ""
            for page_num, page in enumerate(reader.pages):
                page_text = page.extract_text() or ""
                text += page_text + "\n"
                # Chunking
                for i in range(0, len(page_text), chunk_size):
                    chunk = page_text[i:i+chunk_size]
                    if chunk.strip():
                        self.chunks.append({
                            'text': chunk.strip(),
                            'source': os.path.basename(pdf_path),
                            'page': page_num+1,
                            'embedding': None
                        })
        except Exception as e:
            print(f"[PDF KB] Error reading {pdf_path}: {e}")

    def search(self, query, top_k=5):
        if not self.chunks or self.embeddings is None or len(self.embeddings) == 0:
            return []
        query_emb = self.model.encode([query], convert_to_numpy=True)[0]
        scores = util.cos_sim(query_emb, self.embeddings)[0].cpu().numpy()
        top_idx = np.argsort(scores)[::-1][:top_k]
        return [self.chunks[i] for i in top_idx]

    def answer(self, query, detail_level='auto'):
        """
        detail_level: 'auto', 'detailed', 'short', '30s', 'concise'
        """
        results = self.search(query, top_k=8 if detail_level in ['detailed', 'auto'] else 3)
        if not results:
            return "Sorry, I couldn't find relevant information in your PDFs."
        # Compose answer
        if detail_level in ['detailed', 'auto']:
            answer = "\n\n".join([f"From {r['source']} (page {r['page']}):\n{r['text']}" for r in results])
        else:
            # Short/30s answer: summarize top 1-2 chunks
            answer = " ".join([r['text'] for r in results[:2]])
            # Truncate to ~400 chars for 30s speech
            if len(answer) > 400:
                answer = answer[:400].rsplit(' ', 1)[0] + '...'
        return answer

def extract_chapter_text(pdf_path, chapter_name_or_number):
    """
    Extract text for a specific chapter/section from a PDF.
    This is a simple heuristic: looks for the chapter name/number in the text and extracts until the next chapter.
    """
    try:
        reader = PyPDF2.PdfReader(pdf_path)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() or ""
        # Find chapter start
        start_idx = full_text.lower().find(str(chapter_name_or_number).lower())
        if start_idx == -1:
            return None
        # Try to find the next chapter/section
        next_chapter_idx = full_text.lower().find("chapter", start_idx + 10)
        chapter_text = full_text[start_idx:next_chapter_idx] if next_chapter_idx != -1 else full_text[start_idx:]
        return chapter_text.strip()
    except Exception as e:
        print(f"[PDF KB] Error extracting chapter: {e}")
        return None


def generate_mcqs_from_pdf(pdf_name, chapter_name_or_number, num_questions=20):
    """
    Generate MCQ questions from a specific chapter/section of a PDF.
    Returns a list of dicts: {question, options, answer}
    """
    pdf_path = os.path.join(PDF_FOLDER, pdf_name)
    chapter_text = extract_chapter_text(pdf_path, chapter_name_or_number)
    if not chapter_text or len(chapter_text) < 200:
        return ["Could not find enough content for the specified chapter/section."]
    # Use a language model to generate MCQs
    # We'll use HuggingFace's text-generation pipeline (requires internet for first download)
    generator = pipeline("text-generation", model="gpt2", max_length=512)
    mcqs = []
    prompt = (
        f"Generate {num_questions} multiple choice questions (with 4 options each, one correct answer) "
        f"from the following text for exam preparation. Format: Question, Options (A-D), and Answer.\nText:\n{chapter_text[:2000]}"
    )
    try:
        result = generator(prompt, num_return_sequences=1)[0]['generated_text']
        # Simple parsing: split by 'Question' or newlines
        questions = [q.strip() for q in result.split('Question') if q.strip()]
        for q in questions:
            if len(mcqs) >= num_questions:
                break
            # Try to parse options and answer
            lines = q.split('\n')
            question_text = lines[0].strip(':').strip()
            options = []
            answer = None
            for line in lines[1:]:
                if line.strip().startswith(('A)', 'B)', 'C)', 'D)')):
                    options.append(line.strip())
                if line.lower().startswith('answer'):
                    answer = line.split(':')[-1].strip()
            if question_text and len(options) == 4 and answer:
                mcqs.append({
                    'question': question_text,
                    'options': options,
                    'answer': answer
                })
        if not mcqs:
            mcqs.append("Could not parse MCQs. Try a different chapter or check the PDF formatting.")
        return mcqs
    except Exception as e:
        return [f"Error generating MCQs: {e}"]

# Global instance
pdf_kb = PDFKnowledgeBase()

def answer_from_pdfs(query, detail_level='auto'):
    """
    Ask a question using only the content from PDFs in Trinetra_Local_Learning/PDFs/.
    detail_level: 'detailed', 'short', '30s', 'concise', or 'auto'
    """
    return pdf_kb.answer(query, detail_level=detail_level)

if __name__ == "__main__":
    print("PDF Knowledge Q&A Demo")
    while True:
        q = input("Ask a question (or 'exit'): ")
        if q.strip().lower() == 'exit':
            break
        mode = input("Detail level (detailed/short/30s/auto): ")
        print("\nAnswer:\n" + answer_from_pdfs(q, detail_level=mode or 'auto'))