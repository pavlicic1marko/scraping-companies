#!/usr/bin/env python3
# Robustniji ekstraktor: pravi dict i stampa ga (JSON).
# pip install beautifulsoup4

import re, json
from pathlib import Path
from bs4 import BeautifulSoup

DESIRED_KEYS = [
    "names", "MB", "Datum osnivanja", "Delatnost",
    "Telefon", "Email", "Zastupnik", "Vlasnik",
    "Ukupni prihodi", "Broj zaposlenih",
]

LABEL_MAP_PATTERNS = [
    (["naziv"], "names"),
    (["matični broj", "maticni broj", "mb"], "MB"),
    (["datum osnivanja"], "Datum osnivanja"),
    (["delatnost"], "Delatnost"),
    (["telefon", "tel"], "Telefon"),
    (["e-mail", "email", "mail"], "Email"),
    (["zastupnici", "zastupnik"], "Zastupnik"),
    (["vlasnici", "vlasnik"], "Vlasnik"),
    (["ukupni prihodi", "prihodi", "prihod", "prihdi"], "Ukupni prihodi"),
    (["broj zaposlenih", "zaposlenih"], "Broj zaposlenih"),
]

def _norm(s: str) -> str:
    if s is None: return ""
    s = re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip().lower()
    repl = {"č":"c","ć":"c","š":"s","ž":"z","đ":"dj"}
    for k,v in repl.items(): s = s.replace(k, v)
    return s

def _label_to_key(label_text: str):
    n = _norm(label_text).rstrip(":")
    for patterns, key in LABEL_MAP_PATTERNS:
        for p in patterns:
            if p in n:
                return key
    return None

def _cell_text(cell) -> str:
    # Tekst + fallback za mail/tel linkove
    txt = cell.get_text(" ", strip=True).replace("\xa0", " ")
    # Ekstrahuj href-ove (mail/tel) ako postoje
    links = []
    for a in cell.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("mailto:"):
            links.append(href.replace("mailto:", "").strip())
        elif href.startswith("tel:"):
            links.append(href.replace("tel:", "").strip())
    if links:
        # Ako su i tekst i link, spoji bez duplikata
        parts = [txt] if txt else []
        for l in links:
            if l and l not in parts:
                parts.append(l)
        return "; ".join(p for p in parts if p)
    return txt

def extract_company_from_html(html_path: Path) -> dict:
    data = {k: "" for k in DESIRED_KEYS}
    soup = BeautifulSoup(open(html_path, "rb"), "html.parser")

    # Primarni izvor: table/tbody/tr
    tables = soup.find_all("table")
    rows = []
    for t in tables:
        tb = t.find("tbody")
        rows.extend((tb or t).find_all("tr"))

    # Ako nema tabela, probaj sve <tr> u dokumentu
    if not rows:
        rows = soup.find_all("tr")

    for tr in rows:
        cells = tr.find_all(["th","td"])
        if not cells:
            continue

        # Ako je samo jedna ćelija, probaj split po dvotački
        if len(cells) == 1:
            text = _cell_text(cells[0])
            if ":" in text:
                left, right = text.split(":", 1)
                key = _label_to_key(left)
                if key:
                    val = right.strip()
                    if val:
                        data[key] = (data[key] + "; " if data[key] else "") + val
            continue

        # Inače: prva ćelija = label, ostale skupi u vrednost
        label = _cell_text(cells[0])
        values = [_cell_text(c) for c in cells[1:]]
        value = "; ".join(v for v in values if v)

        key = _label_to_key(label)
        if key and value:
            # append ako već ima nešto (više vlasnika/zastupnika/tel)
            if data[key]:
                # izbegni duplikate
                existing = set([v.strip() for v in data[key].split(";") if v.strip()])
                for v in [v.strip() for v in value.split(";") if v.strip()]:
                    if v not in existing:
                        data[key] += f"; {v}"
                        existing.add(v)
            else:
                data[key] = value

    # Fallback: naziv iz <title> ako ga nema
    if not data["names"]:
        title = soup.find("title")
        if title and title.text.strip():
            data["names"] = title.text.strip()

    # Heuristike za Telefon/Email ako su izvan tabela (ponekad stoje odvojeno)
    if not data["Email"]:
        for a in soup.find_all("a", href=True):
            if a["href"].lower().startswith("mailto:"):
                mail = a["href"][7:].strip()
                if mail and mail not in data["Email"]:
                    data["Email"] = (data["Email"] + "; " if data["Email"] else "") + mail
    if not data["Telefon"]:
        for a in soup.find_all("a", href=True):
            if a["href"].lower().startswith("tel:"):
                tel = a["href"][4:].strip()
                if tel and tel not in data["Telefon"]:
                    data["Telefon"] = (data["Telefon"] + "; " if data["Telefon"] else "") + tel

    # Heuristika za MB ako nije eksplicitno nađen
    if not data.get("MB"):
        joined = " ".join([str(v) for v in data.values() if isinstance(v, str)])
        m = re.search(r"\b\d{6,12}\b", joined)
        if m:
            data["MB"] = m.group(0)

    return data

def main(directory: str = "."):
    base = Path(directory)
    results = []
    for p in sorted(base.glob("*.html")):
        try:
            results.append({"_file": p.name, **extract_company_from_html(p)})
        except Exception as e:
            results.append({"_file": p.name, "_error": str(e)})
    print(json.dumps(results, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()