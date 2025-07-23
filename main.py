import asyncio
from Proxy import get_https_proxies
from get_all_company_information import get_financial_and_employee_data
from create_excel import  append_data_to_excel

proxy = asyncio.run(get_https_proxies())
data = asyncio.run(get_financial_and_employee_data(proxy))
append_data_to_excel("firme_scraped.xlsx",data)