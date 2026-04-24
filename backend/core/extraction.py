import re
from typing import Dict, Optional
import spacy


class Extractor:
    def __init__(self, llm_service=None):
        self.llm_service = llm_service
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            self.nlp = None

    def extract(self, text: str) -> Dict:
        data = {}
        data.update(self._regex_extract(text))
        if self.nlp:
            data.update(self._ner_extract(text))
        if self._is_incomplete(data) and self.llm_service:
            data.update(self._llm_extract(text))
        return data

    def _regex_extract(self, text: str) -> Dict:
        data = {}
        # Vendor
        vendor_match = re.search(r'(?:vendor|from|bill to|supplier)[:\s]+([A-Za-z0-9\s&.,]+?)(?:\n|invoice)', text, re.IGNORECASE)
        if vendor_match:
            data['vendor'] = vendor_match.group(1).strip()
        
        # Total amount
        total_match = re.search(r'(?:total|amount due|grand total)[:\s]*(?:INR|USD|EUR)?\s*([\d,]+\.?\d*)', text, re.IGNORECASE)
        if total_match:
            data['total_amount'] = float(total_match.group(1).replace(',', ''))
        
        # Invoice date
        inv_date = re.search(r'(?:invoice date|date)[:\s]*(\d{1,2}[-/]\d{1,2}[-/]\d{4})', text, re.IGNORECASE)
        if inv_date:
            data['invoice_date'] = inv_date.group(1)
        
        # Due date
        due_date = re.search(r'(?:due date|payment due)[:\s]*(\d{1,2}[-/]\d{1,2}[-/]\d{4})', text, re.IGNORECASE)
        if due_date:
            data['due_date'] = due_date.group(1)
        
        # Currency
        currency_match = re.search(r'\b(INR|USD|EUR|GBP)\b', text)
        if currency_match:
            data['currency'] = currency_match.group(1)
        
        return data

    def _ner_extract(self, text: str) -> Dict:
        if not self.nlp:
            return {}
        doc = self.nlp(text[:5000])  # limit for performance
        data = {}
        for ent in doc.ents:
            if ent.label_ == "ORG" and 'vendor' not in data:
                data['vendor'] = ent.text
            elif ent.label_ == "MONEY" and 'total_amount' not in data:
                amount_str = re.sub(r'[^\d.]', '', ent.text)
                if amount_str:
                    data['total_amount'] = float(amount_str)
        return data

    def _llm_extract(self, text: str) -> Dict:
        prompt = f"""Extract the following fields from this invoice text. Return ONLY a JSON object.
Fields: vendor, invoice_date, due_date, total_amount, currency

Text:
{text[:2000]}

JSON:"""
        try:
            response = self.llm_service.generate(prompt)
            import json
            return json.loads(response)
        except Exception:
            return {}

    def _is_incomplete(self, data: Dict) -> bool:
        required = ['vendor', 'total_amount', 'invoice_date']
        return not all(data.get(k) for k in required)
