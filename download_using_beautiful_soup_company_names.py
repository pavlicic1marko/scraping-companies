from bs4 import BeautifulSoup
# Učitaj HTML iz fajla ili stringa (ovde stavljen primer kao string)
with open("companies_ns2.html", "r", encoding="utf-8") as file:
    html = file.read()

# Parsiranje HTML-a
soup = BeautifulSoup(html, "html.parser")

# Lista u koju će se smestiti imena kompanija
company_names = []

# Traženje svih <div> sa klasom 'col-md-6'
company_divs = soup.find_all("div", class_="col-md-6")

# Iteracija kroz div-ove i ekstrakcija <a> tagova
for div in company_divs:
    a_tag = div.find("a")
    if a_tag and a_tag.text.strip():
        company_names.append(a_tag.text.strip())
first_50_companies = company_names[:50]
x_companies = first_50_companies[0:50]

# Ispis rezultata
print("Ukupno pronađenih firmi:", len(x_companies))
print(x_companies)