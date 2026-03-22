import fitz  # PyMuPDF


class PDFExtractionError(Exception):
    pass


def extract_text_from_pdf(file_bytes):
    if not file_bytes:
        raise PDFExtractionError("The uploaded PDF is empty.")

    text_chunks = []

    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            for page in doc:
                page_text = page.get_text("text")
                page_text = page_text.replace("\u2022", "\n- ")
                page_text = page_text.replace("\uf0b7", "\n- ")
                text_chunks.append(page_text.strip())
    except Exception as exc:
        raise PDFExtractionError("Could not read this PDF. Please upload a valid, text-readable PDF file.") from exc

    extracted = "\n\n".join(chunk for chunk in text_chunks if chunk).strip()
    if not extracted:
        raise PDFExtractionError("No readable text was found in this PDF. Try a clearer or text-based PDF.")

    return extracted
