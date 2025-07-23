import openpyxl
from openpyxl.reader.excel import load_workbook
from openpyxl.workbook import Workbook
import os

def create_excel_file(filename: str, data: dict):
    wb = Workbook()
    ws = wb.active
    ws.title = "Firme"

    # Upisivanje zaglavlja iz ključeva rečnika
    headers = list(data.keys())
    ws.append(headers)

    wb.save(filename)
    print(f"Excel fajl '{filename}' je uspešno kreiran sa kolonama.")

def append_data_to_excel(filename: str, data: dict):
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Fajl '{filename}' ne postoji. Kreiraj ga prvo sa 'create_excel_file'.")

    wb = load_workbook(filename)
    ws = wb.active

    # Koristi prvi red kao referencu za redosled kolona
    headers = [cell.value for cell in ws[1]]
    row = [data.get(key, "") for key in headers]
    ws.append(row)

    wb.save(filename)
    print(f"Podaci su dodati u fajl '{filename}'.")

dist1234={'Broj zaposlenih': '19,00', 'Ukupni prihodi': '6.069.217.000,00', 'Ukupni rashodi': '6.066.709.000,00', 'Neto dobitak/gubitak': '2.511.000,00', 'Kapital': '440.617.000,00', 'Obrtna imovina': '1.343.675.000,00', 'Kratkoročne obaveze': '965.359.000,00', 'Dugoročne obaveze': '0,00', 'Ebitda': '2.508.000,00', 'Prosečna bruto plata po zaposlenom': '272.820,18', 'PIB': '111426988', 'MB': '21480568', 'Datum osnivanja': '10.5.2019.', 'Delatnost': '4120 -\n                                    Izgradnja stambenih i nestambenih zgrada;', 'Veličina preduzeća': 'Malo', 'Telefon': '0691650622', 'Email': 'cscec.serbia.001@gmail.com', 'Vlasnik': 'China Construction First Group Corporation Limited(100,00%)', 'Zastupnik': 'Shuai Chen, Direktor'}
dict111={'Broj zaposlenih': '3,00', 'Ukupni prihodi': '74.240.000,00', 'Ukupni rashodi': '73.345.000,00', 'Neto dobitak/gubitak': '806.000,00', 'Kapital': '26.794.000,00', 'Obrtna imovina': '29.171.000,00', 'Kratkoročne obaveze': '5.244.000,00', 'Dugoročne obaveze': '0,00', 'Ebitda': '895.000,00', 'Prosečna bruto plata po zaposlenom': '69.111,11', 'PIB': '105253155', 'MB': '60909229', 'Datum osnivanja': '2.11.2007.', 'Delatnost': '4778 -\n                                    Ostala trgovina na malo novim proizvodima u specijalizovanim prodavnicama;', 'Veličina preduzeća': 'Mikro', 'Telefon': '013651072\n0638326949', 'Email': 'd.plakalovic@gmail.com', 'Vlasnik': 'Dejan Plakalović(100,00%)', 'Zastupnik': None}

