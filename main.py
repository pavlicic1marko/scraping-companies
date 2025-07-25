import asyncio
import random
import time

from Proxy import get_https_proxies
from get_all_company_information import get_financial_and_employee_data
from create_excel import  append_data_to_excel
from search_for_companies import get_first_company_link
from search_go_to_first_scrape import get_first_company_data

company_names=['Energotehnika-Juzna Backa doo Novi Sad','KARIN KOMERC MD DOO NOVI SAD','GAT DOO NOVI SAD','ENERGY NET DOO','EXTRA - AUTO TRANSPORT DRUSTVO SA OGRANICENOM ODGOVORNOSCU VRBAS','NS SQUARE GRADNJA DOO','PROMONT GROUP DOO NOVI SAD','GALENS DOO NOVI SAD','GP BEST IZGRADNJA DOO NOVI SAD','A.R.J TECHNOLOGY d.o.o. Novi Sad','ZGOP DOO']
not_scraped_companies=[]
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
