def read_file(name, data):

    if len(data) > 15 * 1024 * 1024:
        raise ValueError("File exceeds 15 MB.")

    pages = []

    try:
        # PDF file processing
        if name.lower().endswith(".pdf"):

            pdf = PdfReader(BytesIO(data))

            for page in pdf.pages:
                text = page.extract_text() or ""
                pages.append(text)

        # Word document processing
        elif name.lower().endswith(".docx"):

            doc = Document(BytesIO(data))
            lines = []

            # Extract paragraphs
            for paragraph in doc.paragraphs:
                lines.append(paragraph.text)

            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        lines.append(cell.text)

            pages = ["\n".join(lines)]

        # Text file processing
        elif name.lower().endswith(".txt"):

            pages = [data.decode("utf-8-sig")]

        else:
            raise ValueError("Unsupported file format.")

    except Exception as exc:

        raise ValueError(
            "Unable to read document. Please upload "
            "a valid PDF, DOCX or TXT file."
        ) from exc

    # Calculate total word count
    count = sum(len(page.split()) for page in pages)

    if count == 0:
        raise ValueError(
            "No readable text found. "
            "Scanned PDFs require OCR."
        )

    # Validate document length
    if sum(len(page) for page in pages) > 2000000:
        raise ValueError(
            "Document is too large. "
            "Please upload a smaller chapter."
        )

    # Create document chunks
    chunks = []

    for page_number, page_text in enumerate(pages, 1):

        for part in split_text(page_text):

            chunks.append((page_number, part))

    return count, chunks
