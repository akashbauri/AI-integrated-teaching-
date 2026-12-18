import os
import requests
import streamlit as st
from dotenv import load_dotenv
from groq import Groq, APIError
from io import BytesIO
import re
from xml.sax.saxutils import escape
from docx import Document
from pypdf import PdfReader
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def split_text(text, size=1000, overlap=150):
    if not 0 <= overlap < size:
        raise ValueError("Invalid overlap")
    text = " ".join(text.split())
    start = 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            cut = text.rfind(" ", start + max(size // 2, overlap + 1), end)
            if cut > start:
                end = cut
        yield text[start:end]
        if end == len(text):
            break
        start = end - overlap

def read_file(name, data):
    if len(data) > 15*1024**2:
        raise ValueError("File exceeds 15 MB.")
    try:
        if name.lower().endswith(".pdf"):
            pdf = PdfReader(BytesIO(data))
            pages = [p.extract_text() or "" for p in pdf.pages]
        elif name.lower().endswith(".docx"):
            doc = Document(BytesIO(data))
            pages = ["\n".join([p.text for p in doc.paragraphs] +
                     [c.text for t in doc.tables for r in t.rows for c in r.cells])]
