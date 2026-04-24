import pytest
from backend.core.preprocessing import Preprocessor
from backend.core.chunking import Chunker
from backend.core.anomaly import AnomalyDetector


class TestPreprocessor:
    def setup_method(self):
        self.p = Preprocessor()

    def test_collapses_whitespace(self):
        assert self.p.clean_text("hello   world") == "hello world"

    def test_normalizes_currency(self):
        result = self.p.clean_text("Rs. 500")
        assert "INR" in result

    def test_normalizes_date_format(self):
        result = self.p.clean_text("Date: 10/04/2026")
        assert "10-04-2026" in result

    def test_removes_urls(self):
        result = self.p.clean_text("Visit http://example.com for details")
        assert "http" not in result


class TestChunker:
    def setup_method(self):
        self.c = Chunker()

    def test_returns_list(self):
        chunks = self.c.split("word " * 100)
        assert isinstance(chunks, list)
        assert len(chunks) > 0

    def test_chunk_size_respected(self):
        text = " ".join([f"word{i}" for i in range(1000)])
        chunks = self.c.split(text, chunk_size=100, overlap=10)
        for chunk in chunks:
            assert len(chunk.split()) <= 100

    def test_empty_text(self):
        assert self.c.split("") == []


class TestAnomalyDetector:
    def setup_method(self):
        self.d = AnomalyDetector()

    def test_detects_missing_fields(self):
        data = {"doc_id": "test", "vendor": None, "invoice_date": None,
                "due_date": None, "total_amount": None}
        anomalies = self.d.detect(data)
        types = [a['type'] for a in anomalies]
        assert "missing_fields" in types

    def test_no_anomalies_on_complete_data(self):
        data = {"doc_id": "test", "vendor": "ACME", "invoice_date": "10-04-2026",
                "due_date": "10-05-2026", "total_amount": 1000.0, "raw_text": "total 1000"}
        anomalies = self.d.detect(data)
        types = [a['type'] for a in anomalies]
        assert "missing_fields" not in types

    def test_detects_date_logic_error(self):
        data = {"doc_id": "test", "vendor": "ACME", "invoice_date": "10-05-2026",
                "due_date": "10-04-2026", "total_amount": 1000.0}
        anomalies = self.d.detect(data)
        types = [a['type'] for a in anomalies]
        assert "date_logic" in types
