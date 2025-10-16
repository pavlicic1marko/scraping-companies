import re

from bs4 import BeautifulSoup
from email_validator import validate_email, EmailNotValidError

from create_excel import append_data_to_excel


def get_financial_and_employee_data_from_html(filename: str) -> dict[str, str | None]:
    with open("firme/"+filename, "r", encoding="utf-8") as file:
        html = file.read()
    soup = BeautifulSoup(html, "html.parser")

    keys_to_find = [
        "Broj zaposlenih", "Ukupni prihodi", "Ukupni rashodi", "Neto dobitak/gubitak",
        "Kapital", "Obrtna imovina", "Kratkoročne obaveze", "Dugoročne obaveze", "Ebitda",
        "Prosečna bruto plata po zaposlenom", "Naziv", "PIB", "MB", "Datum osnivanja",
        "Delatnost", "Veličina preduzeća", "Telefon", "Email", "Vlasnik", "Zastupnik", "WEB"
    ]

    results = {key: None for key in keys_to_find}

    # -------------------- TABELA - Fin. podaci --------------------
    table_rows = soup.select("#main-content tr.hoverable")
    for row in table_rows:
        label_elem = row.select_one("td:first-child span")
        if not label_elem:
            continue

        label_text = label_elem.get_text(strip=True)
        if label_text in keys_to_find:
            data_tds = row.select("td.text-right[data-title]")
            latest_value = None
            latest_year = -1

            for td in data_tds:
                year_str = td.get("data-title", "")
                try:
                    year = int(year_str)
                    if year > latest_year:
                        latest_year = year
                        latest_value = td.get_text(strip=True)
                except ValueError:
                    continue

            if latest_value:
                results[label_text] = latest_value

    # -------------------- Biznis informacije --------------------
    summary_dl = soup.select_one("#business-summary-collapse dl")
    if summary_dl:
        dt_tags = summary_dl.find_all("dt")
        for dt in dt_tags:
            label = dt.get_text(strip=True)
            if label in keys_to_find:
                dd = dt.find_next_sibling("dd")
                if dd:
                    results[label] = dd.get_text(strip=True)

    # -------------------- Kontakt podaci --------------------
    contact_section = None
    for section in soup.select("section.panel"):
        if "Kontakti" in section.get_text():
            contact_section = section
            break

    if contact_section:
        dt_tags = contact_section.find_all("dt")
        for dt in dt_tags:
            label = dt.get_text(strip=True).lower()
            dd = dt.find_next_sibling("dd")
            if dd:
                value = dd.get_text(strip=True)
                if "tel" in label:
                    results["Telefon"] = value
                elif "e-mail" in label:
                    results["Email"] = value
                elif "vlasnik" in label:
                    results["Vlasnik"] = value
                elif "zastupnik" in label:
                    results["Zastupnik"] = value
    #clean email
    raw = results["Email"]
    if raw is not None:
        pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?=[^a-zA-Z]|$)"
        candidates = re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", raw)
        clean = []
        for c in candidates:
            # Try ever-shortening the string until it's a valid email
            for i in range(len(c), 0, -1):
                try:
                    v = validate_email(c[:i])
                    clean.append(v.email)
                    break
                except EmailNotValidError:
                    continue

        print(clean)
        results["Email"]=clean[0]

    #get better company name
    company_name_tag = soup.find('h1', {'itemprop': 'name'})

    if company_name_tag:
        company_name = company_name_tag.text.strip()
        print("Naziv kompanije:", company_name)
        results["Naziv"] = company_name
    else:
        print("Naziv kompanije nije pronađen.")

    return results

if __name__ == "__main__":
    data = get_financial_and_employee_data_from_html("TRON.html")
    append_data_to_excel("firme_scraped.xlsx", data)