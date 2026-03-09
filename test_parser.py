from utils.pdf_parser import extract_text_from_pdf

if __name__ == "__main__":
    file_path = "data/sample_contract.pdf"  # change filename if needed
    text = extract_text_from_pdf(file_path)

    print("---- Extracted Text Preview ----")
    print(text[:1000])  # print first 1000 characters