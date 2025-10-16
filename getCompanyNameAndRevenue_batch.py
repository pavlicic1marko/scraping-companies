from bs4 import BeautifulSoup
import json
from pathlib import Path

# Folder sa HTML fajlovima
BASE_DIR = Path("1000 novih firmi")

# Ako želiš drugi izlazni folder, promeni ovde (podrazumevano: isti folder kao ulaz)
OUTPUT_DIR = BASE_DIR  # ili npr. Path("1000 novih firmi/izlaz"); OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def clean(txt: str) -> str:
    return " ".join(txt.split()).strip()

def extract_companies_from_html(html_path: Path, limit: int = 50):
    with html_path.open("r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    container = soup.find("div", id="companyResults")
    if not container:
        return []

    rows = container.find_all("div", class_="row tableData")
    companies = []

    for row in rows[:limit]:
        name_tag = row.find("a", class_="companyName")
        revenue_col = row.find("div", class_="col-md-2 last")

        if not name_tag or not revenue_col:
            continue

        name = clean(name_tag.get_text())
        revenue_text = clean(revenue_col.get_text())

        # Nađi poslednji token koji počinje sa "$"
        value = None
        for part in revenue_text.split():
            if part.startswith("$"):
                value = part
        if value is None:
            value = revenue_text

        companies.append({name: value})

    return companies

def main():
    if not BASE_DIR.exists():
        raise SystemExit(f"Folder ne postoji: {BASE_DIR.resolve()}")

    html_files = sorted([p for p in BASE_DIR.glob("*.html") if p.is_file()])
    if not html_files:
        raise SystemExit(f"Nema .html fajlova u: {BASE_DIR.resolve()}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    total = 0
    for html_path in html_files:
        companies = extract_companies_from_html(html_path, limit=50)

        # Ime izlaznog fajla prema imenu ulaznog fajla, ali sa .json ekstenzijom
        out_path = OUTPUT_DIR / (html_path.stem + ".json")
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(companies, f, ensure_ascii=False, indent=2)

        print(f"Snimljeno: {out_path}  (zapisa: {len(companies)})")
        total += len(companies)

    print(f"Gotovo. Ukupno zapisa kroz sve fajlove: {total}")

if __name__ == "__main__":
    main()
