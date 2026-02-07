import PyPDF2

def extract_text_from_pdf(file):
    """PDF file se text nikalne ka function"""
    try:
        pdf_reader = PyPDF2.PdfReader(file)
        text = ""
        for page in pdf_reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
        return text.strip()
    except Exception as e:
        return f"Error: {e}"