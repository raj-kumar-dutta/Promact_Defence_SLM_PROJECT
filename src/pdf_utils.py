def extract_pdf(uploaded):
    import fitz
    pdf = fitz.open(stream=uploaded.getvalue(), filetype="pdf")
    pages = []
    for n, page in enumerate(pdf, 1):
        text = page.get_text("text", sort=True)
        if text.strip():
            pages.append(f"[Page {n}]\\n{text}")
    return "\\n".join(pages).strip()
