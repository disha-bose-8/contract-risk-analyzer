import os
import csv
from utils.pdf_parser import extract_text_from_pdf
from utils.clause_splitter import split_into_clauses

DATA_FOLDER = "data"
OUTPUT_FILE = "data/all_clauses.csv"

all_clauses = []

for filename in os.listdir(DATA_FOLDER):
    if filename.endswith(".pdf"):
        file_path = os.path.join(DATA_FOLDER, filename)
        print(f"Processing: {filename}")

        text = extract_text_from_pdf(file_path)
        clauses = split_into_clauses(text)

        for clause in clauses:
            all_clauses.append([filename, clause])

# Save to CSV
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["source_file", "text"])
    writer.writerows(all_clauses)

print(f"\nTotal clauses collected: {len(all_clauses)}")
print("Export completed.")