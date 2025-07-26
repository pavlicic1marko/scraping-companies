import asyncio
import random
import time

from Proxy import get_https_proxies
from get_all_company_information import get_financial_and_employee_data
from create_excel import  append_data_to_excel
from search_for_companies import get_first_company_link
from search_go_to_first_scrape import get_first_company_data

company_names= \
    ['SLOVAN-PROGRES DOO SELENCA', 'RAZ INVEST DOO', 'JKP STAN NOVI SAD',
     'BRICKEN DOO NOVI SAD', 'ESCO ELIOS DOO', 'VELEBIT GRADNJA DOO', 'SWEET LIFE GRADNJA DOO', 'BAUEN DOO VRBAS',
     'GP RAZ DOO NOVI SAD', 'DeHIDRA 021 DOO FUTOG', 'NS KONCEPT DOO NOVI SAD',
     'KABELNET DOO NOVI SAD', 'AMAKS GRADNJA DOO', 'INDAS DOO NOVI SAD', 'ARHIKOM DOO NOVI SAD',
     'MODENA GRADNJA ZLATIBOR DOO NOVI SAD', 'Fudong Construction Zhejiang Co. Ltd. Ogranak Novi Sad',
     'TATARSKO BRDO RESIDENCE DOO', 'TESLA PALACE DOO NOVI SAD', 'MIL-GRADNJA-1991 DOO', 'SIMBO GRADNjA doo Veternik',
     'ADA SYSTEM DOO', 'MIO COMPANY DOO NOVI SAD', 'MISTRAL INVEST 021 DOO', 'TEHNOGRADNJA IMS DOO NOVI SAD',
     'TAKEUCHI RS DOO NOVI SAD', 'LAZOVIC GRADNJA DOO NOVI SAD', 'BAPEXINVEST DOO NOVI SAD', 'RADUN INZENJERING DOO',
     'IN STAN GRADNJA DOO, NOVI SAD', 'HBT ENGINEERING DOO VETERNIK', 'ANAGASTUM GRADNJA DOO Novi Sad',
     'MAX MONTING DOO SRBOBRAN', 'DAK - GRADNJA DOO BEOCIN',
     'PREDUZECE ZA GRADJEVINARSTVO, TRGOVINU I USLUGE, EXPORT IMPORT KONSTRUKTOR-INZENJERING DOO BILECA-POSLOVNICA NOVI SAD',
     'MD INVEST 011 DOO NOVI SAD', 'CHW INSTAL DOO', 'BUDUCNOST DOO NOVI SAD', 'VD SAJKASKA D.O.O. NOVI SAD',
     'ENERGOMONTAZA DOO NOVI SAD', 'SUUNIKO SOLUTIONS D.O.O. VETERNIK', 'STAN INVEST 021 DOO', 'DOO BOREXPORT NOVI SAD',
     'STABILNOST DOO NOVI SAD', 'BASH GRADNJA DOO', 'MPM CONSTRUCTION PLUS DOO NOVI SAD', 'TEL-ING DOO NOVI SAD',
     'CITY RESIDENCE INVEST NS DOO']

not_scraped_companies=[]
proxyes=[]
for company_name in company_names:
    try:
        proxy = asyncio.run(get_https_proxies())
        #company_url = asyncio.run(get_first_company_link(company_name,proxy))
        #data = asyncio.run(get_financial_and_employee_data(proxy,company_url))
        data = asyncio.run(get_first_company_data(company_name,proxy))
        append_data_to_excel("firme_scraped.xlsx",data)
    except Exception as e:
        # Generic exception handling for any other exception
        print(f"An unexpected error occurred: {e}")
        print("did not download data for: "+company_name)
        not_scraped_companies.append(company_name)

    #randomize script
    time.sleep(random.randint(1, 20))

print('Not downloaded companies:',not_scraped_companies)