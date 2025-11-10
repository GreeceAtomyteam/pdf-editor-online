import streamlit as st
from PyPDF2 import PdfReader, PdfWriter
import io

st.set_page_config(page_title="PDF Editor Online", layout="wide")
st.title("PDF Editor Online - Διαγραφή Σελίδων & Λέξεων-Κλειδιών")

# Ανέβασε PDF
uploaded_files = st.file_uploader("Επιλέξτε PDF αρχεία", accept_multiple_files=True, type="pdf")

pages_to_remove_input = st.text_input("Σελίδες προς διαγραφή (πχ 3-5,7)")
keywords_input = st.text_input("Λέξεις-κλειδιά (διαχωρισμένες με κόμμα)")

def parse_pages(pages_input):
    pages = set()
    if pages_input:
        for part in pages_input.split(','):
            if '-' in part:
                start, end = map(int, part.split('-'))
                pages.update(range(start, end+1))
            else:
                pages.add(int(part))
    return pages

def parse_keywords(keywords_input):
    return [k.strip() for k in keywords_input.split(',')] if keywords_input else []

pages_to_remove = parse_pages(pages_to_remove_input)
keywords = parse_keywords(keywords_input)

for uploaded_file in uploaded_files:
    st.subheader(f"Προεπισκόπηση: {uploaded_file.name}")
    reader = PdfReader(uploaded_file)
    page_selection = []
    
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        snippet = text[:300].replace("\n", " ")
        # Checkbox για κάθε σελίδα
        remove_page = st.checkbox(f"Σελίδα {i}: {snippet}", key=f"{uploaded_file.name}_{i}")
        page_selection.append(remove_page)

    if st.button(f"Επεξεργασία & Κατέβασμα {uploaded_file.name}"):
        writer = PdfWriter()
        for i, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            remove = page_selection[i-1] or (i in pages_to_remove)
            for kw in keywords:
                if kw.lower() in text.lower():
                    remove = True
                    break
            if not remove:
                writer.add_page(page)
        
        # Δημιουργία αρχείου για download
        output_pdf = io.BytesIO()
        writer.write(output_pdf)
        output_pdf.seek(0)
        st.download_button(
            label=f"Κατέβασε επεξεργασμένο PDF: {uploaded_file.name}",
            data=output_pdf,
            file_name=f"edited_{uploaded_file.name}",
            mime="application/pdf"
        )
