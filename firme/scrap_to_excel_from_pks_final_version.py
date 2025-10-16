#!/usr/bin/env python3
# pip install beautifulsoup4 openpyxl

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Optional
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.reader.excel import load_workbook

# ---------- PODEŠAVANJA ----------
SHEET_NAME = "Firme"   # promeni ako treba

DESIRED_KEYS = [
    "names", "MB", "Datum osnivanja", "Delatnost",
    "Telefon", "Email", "Zastupnik", "Vlasnik",
    "Ukupni prihodi", "Broj zaposlenih",
]

# Alias nazivi koje Excel već može da koristi (različite varijante zaglavlja)
EXCEL_ALIASES: Dict[str, List[str]] = {
    "names": ["Naziv", "Naziv kompanije", "Ime", "names"],
    "MB": ["Matični broj", "Maticni broj", "MB", "Mat. broj"],
    "Datum osnivanja": ["Datum osnivanja", "Osnivanje", "Dat. osnivanja"],
    "Delatnost": ["Delatnost", "Šifra delatnosti", "Sifra delatnosti"],
    "Telefon": ["Telefon", "Tel", "Kontakt telefon"],
    "Email": ["Email", "E-mail", "E pošta", "E posta", "Mail"],
    "Zastupnik": ["Zastupnik", "Zastupnici", "Direktor", "Ovlašćeno lice", "Ovlasceno lice"],
    "Vlasnik": ["Vlasnik", "Vlasnici", "Osnivač", "Osnivac"],
    "Ukupni prihodi": ["Ukupni prihodi", "Prihodi", "Prihod"],
    "Broj zaposlenih": ["Broj zaposlenih", "Zaposlenih", "Zaposleni"],
}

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

# ---------- NORMALIZACIJA ----------
def _norm(s: str) -> str:
    if s is None: return ""
    s = s.replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip().lower()
    repl = {"č":"c","ć":"c","š":"s","ž":"z","đ":"dj"}
    for k,v in repl.items():
        s = s.replace(k, v)
    return s

def _label_to_key(label_text: str) -> Optional[str]:
    n = _norm(label_text).rstrip(":")
    for patterns, key in LABEL_MAP_PATTERNS:
        for p in patterns:
            if p in n:
                return key
    return None

def _cell_text(cell) -> str:
    txt = cell.get_text(" ", strip=True).replace("\xa0", " ")
    links = []
    for a in cell.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("mailto:"):
            links.append(href.replace("mailto:", "").strip())
        elif href.startswith("tel:"):
            links.append(href.replace("tel:", "").strip())
    if links:
        parts = [txt] if txt else []
        for l in links:
            if l and l not in parts:
                parts.append(l)
        return "; ".join(p for p in parts if p)
    return txt

# ---------- EKSTRAKCIJA IZ HTML ----------
def extract_company_from_html(html_path: Path) -> dict:
    data = {k: "" for k in DESIRED_KEYS}
    soup = BeautifulSoup(open(html_path, "rb"), "html.parser")

    tables = soup.find_all("table")
    rows = []
    for t in tables:
        tb = t.find("tbody")
        rows.extend((tb or t).find_all("tr"))
    if not rows:
        rows = soup.find_all("tr")

    for tr in rows:
        cells = tr.find_all(["th","td"])
        if not cells:
            continue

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

        label = _cell_text(cells[0])
        values = [_cell_text(c) for c in cells[1:]]
        value = "; ".join(v for v in values if v)

        key = _label_to_key(label)
        if key and value:
            if data[key]:
                existing = set([v.strip() for v in data[key].split(";") if v.strip()])
                for v in [v.strip() for v in value.split(";") if v.strip()]:
                    if v not in existing:
                        data[key] += f"; {v}"
                        existing.add(v)
            else:
                data[key] = value

    if not data["names"]:
        title = soup.find("title")
        if title and title.text.strip():
            data["names"] = title.text.strip()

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

    if not data.get("MB"):
        joined = " ".join([str(v) for v in data.values() if isinstance(v, str)])
        m = re.search(r"\b\d{6,12}\b", joined)
        if m:
            data["MB"] = m.group(0)

    return data

# ---------- EXCEL (pametno mapiranje & upis) ----------
def _guess_header_row(ws, max_scan: int = 25) -> int:
    """
    Vraća 1-based indeks reda za zaglavlja. Traži prvi red sa ≥2 ne-prazne ćelije
    i bar jednim nazivom koji liči na neki od aliasa.
    Ako ne nađe, vraća 1.
    """
    # sve moguće alias vrednosti normalizovane
    alias_set = set(_norm(a) for v in EXCEL_ALIASES.values() for a in v) | set(_norm(k) for k in DESIRED_KEYS)
    for r in range(1, min(ws.max_row, max_scan) + 1):
        vals = [ws.cell(row=r, column=c).value for c in range(1, ws.max_column + 1)]
        nonempty = [v for v in vals if v not in (None, "")]
        if len(nonempty) < 2:
            continue
        if any(_norm(str(v)) in alias_set for v in nonempty if isinstance(v, (str, int, float))):
            return r
    return 1

def _read_headers(ws, header_row: int) -> List[str]:
    headers = []
    for c in range(1, ws.max_column + 1):
        headers.append(ws.cell(row=header_row, column=c).value)
    # skini trailing None kolone
    while headers and headers[-1] in (None, ""):
        headers.pop()
    return headers or []

def _build_excel_header_map(headers: List[str]) -> Dict[str, Optional[str]]:
    norm_to_header = {_norm(h): h for h in headers if h is not None}
    mapping: Dict[str, Optional[str]] = {}
    for canonical, aliases in EXCEL_ALIASES.items():
        hit = None
        # kanonsko ime
        if _norm(canonical) in norm_to_header:
            hit = norm_to_header[_norm(canonical)]
        else:
            for a in aliases:
                if _norm(a) in norm_to_header:
                    hit = norm_to_header[_norm(a)]
                    break
        mapping[canonical] = hit  # može biti None
    return mapping

def append_dict_to_excel(filename: str, data: dict, sheet_name: str = SHEET_NAME):
    if os.path.exists(filename):
        wb = load_workbook(filename)
    else:
        wb = Workbook()

    ws = wb[sheet_name] if sheet_name in wb.sheetnames else wb.create_sheet(sheet_name)

    # ako sheet praktično prazan, napiši zaglavlja (kanonska) u prvi red
    if ws.max_row <= 1 and (ws.cell(row=1, column=1).value in (None, "")):
        for j, col in enumerate(DESIRED_KEYS, start=1):
            ws.cell(row=1, column=j, value=col)

    # pronađi red sa zaglavljima
    header_row = _guess_header_row(ws)
    headers = _read_headers(ws, header_row)

    # izgradi mapu python->excel kolona
    hmap = _build_excel_header_map(headers)

    # dodaj kolone koje nedostaju na kraj header reda
    current_last_col = len(headers)
    for canonical, header in hmap.items():
        if header is None:
            current_last_col += 1
            ws.cell(row=header_row, column=current_last_col, value=canonical)
            headers.append(canonical)
            hmap[canonical] = canonical

    # indeks za brzu mapu: naziv kolone -> indeks kolone (1-based)
    header_index = {h: i+1 for i, h in enumerate(headers)}

    # pripremi novi red inicijalno prazan
    new_row_idx = ws.max_row + 1
    # ako postoje prazne “buffer” linije odmah ispod headera i nema podataka, možeš da prepišeš:
    # (ostavljamo append na kraj lista za sigurnost)

    # popuni vrednosti u kolone po mapi
    for canonical_key, value in data.items():
        if canonical_key not in hmap:
            continue
        excel_header = hmap[canonical_key]
        col_idx = header_index[excel_header]
        ws.cell(row=new_row_idx, column=col_idx, value=value)

    wb.save(filename)

# ---------- MAIN ----------
def main(directory: str = ".", excel_file: str = "EXAMPLE.xlsx", sheet_name: str = SHEET_NAME):
    base = Path(directory)
    htmls = sorted(base.glob("*.html"))

    if not os.path.exists(excel_file):
        wb = Workbook()
        # obriši default "Sheet" ako ga ima i napravi ciljani
        if "Sheet" in wb.sheetnames and SHEET_NAME != "Sheet":
            std = wb["Sheet"]
            wb.remove(std)
        ws = wb.create_sheet(sheet_name) if sheet_name not in wb.sheetnames else wb[sheet_name]
        for j, col in enumerate(DESIRED_KEYS, start=1):
            ws.cell(row=1, column=j, value=col)
        wb.save(excel_file)

    for p in htmls:
        record = extract_company_from_html(p)
        append_dict_to_excel(excel_file, record, sheet_name=sheet_name)

    print(f"Završeno. Upisano {len(htmls)} redova u '{excel_file}' / sheet '{sheet_name}'.")

if __name__ == "__main__":
    main()
