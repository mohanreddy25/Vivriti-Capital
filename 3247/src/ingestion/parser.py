import os
import re
import json
import pandas as pd
import pdfplumber
import pytesseract
from PIL import Image
import spacy

# Load spaCy NLP model (Requires: python -m spacy download en_core_web_sm)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spacy 'en_core_web_sm' model not found. Some NLP features may be disabled.")
    nlp = None

class DocumentParser:
    """
    Handles ingestion of various financial documents:
    - PDFs (Annual Reports, Legal Notices)
    - CSV/Excel (Bank Statements, GST Returns)
    - Images (Scanned documents using OCR)
    """
    
    def __init__(self):
        self.litigation_keywords = ["litigation", "lawsuit", "sued", "court", "tribunal", "default", "penalty"]
        
    def parse_pdf(self, file_path, use_ocr=False):
        """Extracts text from a PDF. Falls back to OCR if requested."""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        
            # If standard extraction yields very little text, try OCR (mock implementation for prototype)
            if use_ocr and len(text.strip()) < 100:
                print(f"Applying OCR on {file_path}...")
                # Note: Full PDF-to-Image OCR requires pdf2image and poppler-utils in a real setting.
                # For this prototype, we mention the capability.
                text += "[OCR Processing Applied]"
                
        except Exception as e:
            print(f"Error parsing PDF {file_path}: {e}")
            
        return text

    def parse_image(self, file_path):
        """Extracts text from an image using Tesseract OCR."""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            print(f"Error parsing image {file_path}: {e}")
            return ""

    def parse_csv_excel(self, file_path):
        """Reads tabular data like Bank Statements or GST Returns."""
        try:
            if file_path.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                df = pd.read_excel(file_path)
            else:
                return None
            return df
        except Exception as e:
            print(f"Error reading tabular data {file_path}: {e}")
            return None

    def extract_financials_and_risks(self, text):
        """
        Extracts key financial numbers and detects litigation risks from text.
        """
        results = {
            "financial_entities": [],
            "litigation_mentions": [],
            "raw_text_snippet": text[:500] + "...", # Store a small snippet for UI context
            "extraction_text": text[:10000] # Use a larger block for regex extraction
        }
        
        # 1. Detect litigation mentions
        sentences = re.split(r'(?<=[.!?]) +', text.replace('\n', ' '))
        for sentence in sentences:
            if any(keyword in sentence.lower() for keyword in self.litigation_keywords):
                results["litigation_mentions"].append(sentence.strip())

        # 2. Extract financial figures using spaCy NER
        if nlp:
            doc = nlp(text)
            for ent in doc.ents:
                if ent.label_ in ["MONEY", "PERCENT", "CARDINAL"]:
                    # Keep it simple for the prototype
                    results["financial_entities"].append((ent.text, ent.label_, ent.sent.text.strip()))
                    
        return results

    def process_document(self, file_path):
        """Main entry point to process any supported document."""
        print(f"Processing: {file_path}")
        ext = os.path.splitext(file_path)[1].lower()
        
        parsed_data = {}
        if ext == '.pdf':
            text = self.parse_pdf(file_path, use_ocr=True)
            parsed_data = self.extract_financials_and_risks(text)
        elif ext in ['.jpg', '.jpeg', '.png']:
            text = self.parse_image(file_path)
            parsed_data = self.extract_financials_and_risks(text)
        elif ext in ['.csv', '.xlsx', '.xls']:
            df = self.parse_csv_excel(file_path)
            if df is not None:
                parsed_data = {
                    "columns": list(df.columns),
                    "row_count": len(df),
                    "summary": df.describe().to_dict()
                }
        else:
            print(f"Unsupported file format: {ext}")
            
        return parsed_data

# Example Usage
if __name__ == "__main__":
    parser = DocumentParser()
    # Mock examples:
    # print(parser.process_document("data/raw/sample_annual_report.pdf"))
    # print(parser.process_document("data/raw/bank_statement.csv"))
