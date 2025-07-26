# for file in folder
from beautiful_soup_parse_company import get_financial_and_employee_data_from_html
from create_excel import append_data_to_excel
import os
directory = "./firme"
for filename in os.listdir(directory):
    if os.path.isfile(os.path.join(directory, filename)):
        print(filename)
        data = get_financial_and_employee_data_from_html(filename)
        append_data_to_excel("firme_scraped.xlsx", data)

#for file in dirct:
    #data = get_financial_and_employee_data_from_html(file)
    #append_data_to_excel("firme_scraped.xlsx", data)