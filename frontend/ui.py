import streamlit as st
import requests
import os

st.set_page_config(page_title="Microservices Reviewer", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.title("🔬 PubMed Systematic Review Explorer")

category = st.text_input("Choose a category (np. 'asthma', 'food allergies'):", "food allergies")

def render_section(label, content, key_suffix):
    if not content:
        return

    unique_key = f"{key_suffix}_{label}"
    if unique_key not in st.session_state:
        st.session_state[unique_key] = False

    st.markdown(f"**{label}**")

    if st.session_state[unique_key]:
        st.text_area("", content, height=300, key=f"area_{unique_key}")
        if st.button(f"Collapse {label}", key=f"btn_{unique_key}"):
            st.session_state[unique_key] = False
            st.rerun()
    else:
        st.write(content[:200] + "..." if len(content) > 200 else content)
        if len(content) > 200:
            if st.button(f"Expand {label}", key=f"btn_{unique_key}"):
                st.session_state[unique_key] = True
                st.rerun()

if st.button("Fetch data"):
    st.session_state.clear()

    with st.spinner(f"Searching for: '{category}'..."):
        try:
            response = requests.get(f"{BACKEND_URL}/search-reviews", params={"category": category})
            if response.status_code == 200:
                st.session_state['data'] = response.json()
            else:
                st.error(f"Backend error: {response.status_code}")
        except requests.exceptions.ConnectionError as e:
            st.error(f"API connection error: {e}")

if 'data' in st.session_state:
    results = st.session_state['data']
    st.success(f"Parsed {results['count']} articles.")

    for paper in results['papers']:
        icon = "✅" if paper['status'] == "success" else "⚠️"

        with st.expander(f"{icon} {paper['title']} (PMID: {paper['pmid']})"):
            if paper['status'] == "success":
                sections = paper['content']
                render_section("Introduction", sections['introduction'], paper['pmid'])
                st.divider()
                render_section("Methods", sections['methods'], paper['pmid'])
                st.divider()
                render_section("Results", sections['results'], paper['pmid'])
                st.divider()
                render_section("Discussion", sections['discussion'], paper['pmid'])
            else:
                st.warning(f"Couldn't retrieve the section. Status: {paper['status']}")
                if 'error_detail' in paper:
                    st.code(paper['error_detail'])