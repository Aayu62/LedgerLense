import re


class Preprocessor:
    def clean_text(self, text: str) -> str:
        text = re.sub(r'\s+', ' ', text)                    # collapse whitespace
        text = re.sub(r'[^\x00-\x7F]+', ' ', text)         # remove non-ASCII
        text = re.sub(r'(Page \d+ of \d+)', '', text, flags=re.IGNORECASE)
        text = re.sub(r'\b(www\.|http)\S+', '', text)       # remove URLs
        text = self._normalize_currency(text)
        text = self._normalize_dates(text)
        return text.strip()

    def _normalize_currency(self, text: str) -> str:
        text = re.sub(r'Rs\.?\s*', 'INR ', text)
        text = re.sub(r'\$\s*', 'USD ', text)
        text = re.sub(r'€\s*', 'EUR ', text)
        return text

    def _normalize_dates(self, text: str) -> str:
        # DD/MM/YYYY → DD-MM-YYYY
        text = re.sub(r'(\d{1,2})/(\d{1,2})/(\d{4})', r'\1-\2-\3', text)
        return text
