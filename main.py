import asyncio
from Proxy import get_https_proxies
from get_all_company_information import get_financial_and_employee_data
from create_excel import  append_data_to_excel
from search_for_companies import get_first_company_link
from search_go_to_first_scrape import get_first_company_data

company_names=['Forest Hill Development DOO']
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