from bs4 import BeautifulSoup
import json
# putanja do fajla koji si uploadovao
HTML_PATH = "1000 novih firmi/NS3.html"

def clean(txt: str) -> str:
    return " ".join(txt.split()).strip()

with open(HTML_PATH, "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f, "html.parser")

# 1) Nađi glavni kontejner
container = soup.find("div", id="companyResults")

# 2) Svaki rezultat je jedan red: <div class="row tableData"> … </div>
rows = container.find_all("div", class_="row tableData")

companies = []
for row in rows[:50]:  # uzmi tačno 50
    # Ime firme je <a class="companyName"> … </a>
    name_tag = row.find("a", class_="companyName")
    # Prihod je u <div class="col-md-2 last"> … $X.XXM
    revenue_col = row.find("div", class_="col-md-2 last")

    if not name_tag or not revenue_col:
        continue

    name = clean(name_tag.get_text())
    # Uzmi ceo text iz kolone sa prihodom i očisti
    revenue = clean(revenue_col.get_text())

    # Ukloni eventualne prefikse kao što je "SALES REVENUE ($M) :" i ostavi samo vrednost (npr. "$2.35M")
    # Tražimo poslednji token koji počinje sa "$"
    value = None
    for part in revenue.split():
        if part.startswith("$"):
            value = part
    if value is None:
        # fallback: ako iz nekog razloga nismo našli "$", ostavi ceo tekst
        value = revenue

    companies.append({name: value})

# Provera prvog rezultata
print(companies)
# Očekivano: {"ALEKSANDAR VICENTIC PR IZGRADNJA STAMBENIH I NESTAMBENIH OBJEKATA VIRAP INZENJERING BEOGRAD": "$2.35M"}
with open("firme.json", "w", encoding="utf-8") as f:
    json.dump(companies, f, ensure_ascii=False, indent=2)
