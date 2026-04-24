import streamlit as st
import requests
import json

API_BASE = "http://localhost:8000/api/v1"

st.set_page_config(page_title="LedgerLense", page_icon="🔍", layout="wide")

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🔍 LedgerLense")
    st.caption("AI Financial Document Intelligence")
    st.divider()

    # Upload
    st.subheader("📤 Upload Document")
    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])
    if uploaded_file and st.button("Process Document", type="primary"):
        with st.spinner("Processing..."):
            resp = requests.post(
                f"{API_BASE}/upload",
                files={"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
            )
        if resp.status_code == 200:
            data = resp.json()
            st.success(f"✅ Processed! ID: `{data['doc_id'][:8]}...`")
            st.session_state['last_doc_id'] = data['doc_id']
            st.session_state['docs_cache'] = None  # invalidate cache
        else:
            st.error(f"❌ {resp.json().get('detail', 'Upload failed')}")

    st.divider()

    # Document selector
    st.subheader("📂 Documents")
    if st.button("🔄 Refresh"):
        st.session_state['docs_cache'] = None

    if 'docs_cache' not in st.session_state or st.session_state['docs_cache'] is None:
        try:
            r = requests.get(f"{API_BASE}/documents", timeout=5)
            st.session_state['docs_cache'] = r.json() if r.status_code == 200 else []
        except Exception:
            st.session_state['docs_cache'] = []

    docs = st.session_state.get('docs_cache', [])
    doc_options = {f"{d.get('file_name', 'Unknown')} ({d['doc_id'][:6]})": d['doc_id'] for d in docs}
    doc_options["🌐 All Documents"] = None

    selected_label = st.selectbox("Filter by document", list(doc_options.keys()))
    selected_doc_id = doc_options[selected_label]

# ── Main Area ─────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["💬 Query", "📊 Extracted Data", "⚠️ Anomalies"])

# ── Tab 1: Query ──────────────────────────────────────────────────────────────
with tab1:
    st.subheader("Ask a Question")

    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []

    # Display chat history
    for msg in st.session_state['chat_history']:
        with st.chat_message(msg['role']):
            st.write(msg['content'])
            if msg.get('sources'):
                with st.expander("📎 View Sources"):
                    for i, src in enumerate(msg['sources'], 1):
                        st.text_area(f"Source {i}", src, height=80, disabled=True)
            if msg.get('confidence') is not None:
                st.caption(f"Confidence: {msg['confidence']:.0%}")

    query = st.chat_input("What is the total amount? Who is the vendor?...")
    if query:
        st.session_state['chat_history'].append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.write(query)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                payload = {"query": query}
                if selected_doc_id:
                    payload["doc_id"] = selected_doc_id
                try:
                    resp = requests.post(f"{API_BASE}/query", json=payload, timeout=60)
                    if resp.status_code == 200:
                        result = resp.json()
                        answer = result['answer']
                        sources = result.get('sources', [])
                        confidence = result.get('confidence', 0.0)
                    else:
                        answer = f"Error: {resp.json().get('detail', 'Query failed')}"
                        sources, confidence = [], 0.0
                except requests.exceptions.ConnectionError:
                    answer = "⚠️ Cannot connect to backend. Is the server running?"
                    sources, confidence = [], 0.0

            st.write(answer)
            if sources:
                with st.expander("📎 View Sources"):
                    for i, src in enumerate(sources, 1):
                        st.text_area(f"Source {i}", src, height=80, disabled=True)
            if confidence:
                st.caption(f"Confidence: {confidence:.0%}")

        st.session_state['chat_history'].append({
            "role": "assistant", "content": answer,
            "sources": sources, "confidence": confidence
        })

    if st.session_state['chat_history'] and st.button("🗑️ Clear Chat"):
        st.session_state['chat_history'] = []
        st.rerun()

# ── Tab 2: Extracted Data ─────────────────────────────────────────────────────
with tab2:
    st.subheader("Extracted Fields")

    target_id = selected_doc_id or st.session_state.get('last_doc_id')
    if not target_id:
        st.info("Upload a document or select one from the sidebar.")
    else:
        if st.button("Extract / Refresh Data"):
            with st.spinner("Extracting..."):
                resp = requests.post(f"{API_BASE}/extract/{target_id}", timeout=30)
            if resp.status_code == 200:
                st.session_state['extracted'] = resp.json()
            else:
                st.error(resp.json().get('detail', 'Extraction failed'))

        extracted = st.session_state.get('extracted', {})
        if extracted:
            col1, col2 = st.columns(2)
            fields = [
                ("🏢 Vendor", extracted.get("vendor", "Not Found")),
                ("📅 Invoice Date", extracted.get("invoice_date", "Not Found")),
                ("📅 Due Date", extracted.get("due_date", "Not Found")),
                ("💰 Total Amount", extracted.get("total_amount", "Not Found")),
                ("💱 Currency", extracted.get("currency", "Not Found")),
                ("📄 File", extracted.get("file_name", "—")),
            ]
            for i, (label, value) in enumerate(fields):
                (col1 if i % 2 == 0 else col2).metric(label, value)

            with st.expander("📋 Raw JSON"):
                st.json({k: v for k, v in extracted.items() if k not in ('raw_text',)})

# ── Tab 3: Anomalies ──────────────────────────────────────────────────────────
with tab3:
    st.subheader("Anomaly Detection")

    target_id = selected_doc_id or st.session_state.get('last_doc_id')
    if not target_id:
        st.info("Upload a document or select one from the sidebar.")
    else:
        if st.button("Run Analysis"):
            with st.spinner("Analyzing..."):
                resp = requests.post(f"{API_BASE}/analyze/{target_id}", timeout=30)
            if resp.status_code == 200:
                st.session_state['anomalies'] = resp.json()
            else:
                st.error(resp.json().get('detail', 'Analysis failed'))

        result = st.session_state.get('anomalies', {})
        if result:
            anomalies = result.get('anomalies', [])
            if not anomalies:
                st.success("✅ No anomalies detected")
            else:
                st.warning(f"⚠️ {len(anomalies)} issue(s) found")
                for a in anomalies:
                    severity = a.get('severity', 'warning')
                    icon = "🔴" if severity == "error" else "🟡"
                    with st.expander(f"{icon} {a.get('type', 'Issue').replace('_', ' ').title()}"):
                        st.write(a.get('message', ''))
                        st.caption(f"Severity: {severity}")
