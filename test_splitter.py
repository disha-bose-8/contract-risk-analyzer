from utils.pdf_parser import extract_text_from_pdf
from utils.clause_splitter import split_into_clauses
from utils.risk_analyzer import analyze_clause_risk




if __name__ == "__main__":

    text = extract_text_from_pdf("data/sample_contract.pdf")
    clauses = split_into_clauses(text)

    print(f"Total Clauses Found: {len(clauses)}\n")

    for i , clause in enumerate(clauses[:5]):
        result = analyze_clause_risk(clause)
        print(f"\n--- Clause {i + 1} ---")
        print("Category:" , result["category"])
        print("Risk Score:" , result["risk_score"])