import re
from typing import Dict, List
from backend.core.storage import list_all


class AnomalyDetector:
    REQUIRED_FIELDS = ['vendor', 'invoice_date', 'due_date', 'total_amount']

    def detect(self, data: Dict) -> List[Dict]:
        anomalies = []
        anomalies.extend(self._check_missing_fields(data))
        anomalies.extend(self._check_total_mismatch(data))
        anomalies.extend(self._check_duplicate(data))
        anomalies.extend(self._check_date_logic(data))
        return anomalies

    def _check_missing_fields(self, data: Dict) -> List[Dict]:
        missing = [f for f in self.REQUIRED_FIELDS if not data.get(f)]
        if missing:
            return [{"type": "missing_fields", "severity": "warning",
                     "message": f"Missing fields: {', '.join(missing)}"}]
        return []

    def _check_total_mismatch(self, data: Dict) -> List[Dict]:
        raw_text = data.get('raw_text', '')
        if not raw_text or not data.get('total_amount'):
            return []
        # Find all monetary values in text
        amounts = re.findall(r'(?:INR|USD|EUR)?\s*([\d,]+\.?\d*)', raw_text)
        amounts = [float(a.replace(',', '')) for a in amounts if a]
        total = data['total_amount']
        # Check if any subtotals sum to a different total
        if amounts and total not in amounts:
            return [{"type": "total_mismatch", "severity": "error",
                     "message": f"Extracted total {total} not found verbatim in document"}]
        return []

    def _check_duplicate(self, data: Dict) -> List[Dict]:
        all_docs = list_all()
        for doc in all_docs:
            if doc.get('doc_id') == data.get('doc_id'):
                continue
            if (doc.get('vendor') == data.get('vendor') and
                    doc.get('invoice_date') == data.get('invoice_date') and
                    doc.get('total_amount') == data.get('total_amount')):
                return [{"type": "duplicate", "severity": "error",
                         "message": f"Possible duplicate of document {doc['doc_id']}"}]
        return []

    def _check_date_logic(self, data: Dict) -> List[Dict]:
        inv = data.get('invoice_date')
        due = data.get('due_date')
        if not inv or not due:
            return []
        try:
            from datetime import datetime
            fmt = '%d-%m-%Y'
            inv_dt = datetime.strptime(inv, fmt)
            due_dt = datetime.strptime(due, fmt)
            if due_dt < inv_dt:
                return [{"type": "date_logic", "severity": "error",
                         "message": "Due date is before invoice date"}]
        except ValueError:
            pass
        return []
