import requests
from bs4 import BeautifulSoup
import urllib.parse
import pandas as pd
import asyncio
from playwright.async_api import async_playwright
test=1

async def scrape_companies_with_playwright(base_url, page_number):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        await page.set_extra_http_headers({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"})


        url = f"{base_url}?page={page_number}"
        await page.goto(url)

        # Wait for the main container
        await page.wait_for_selector('#companyResults', state='attached')

        companies = []

        company_blocks = await page.query_selector_all('#companyResults > div.col-md-12.data')

        for block in company_blocks:
            # Company name inside div.col-md-6 > a
            name_el = await block.query_selector('div.col-md-6 a')
            name = (await name_el.inner_text()).strip() if name_el else ''

            # Country inside div.col-md-4, remove "Country:" label div.show-mobile
            country_div = await block.query_selector('div.col-md-4')
            if country_div:
                await page.evaluate('(el) => el.querySelectorAll(".show-mobile").forEach(d => d.remove())', country_div)
                country = (await country_div.inner_text()).strip()
            else:
                country = ''

            # Sales revenue inside div.col-md-2.last, remove "Sales Revenue ($M):" label
            sales_div = await block.query_selector('div.col-md-2.last')
            if sales_div:
                await page.evaluate('(el) => el.querySelectorAll(".show-mobile").forEach(d => d.remove())', sales_div)
                sales = (await sales_div.inner_text()).strip()
            else:
                sales = ''

            companies.append({
                'name': name,
                'country': country,
                'sales_revenue': sales,
            })

        await browser.close()
        return companies

url = 'https://www.dnb.com/business-directory/company-information.construction.rs.html'
page_number = 1
print(asyncio.run(scrape_companies_with_playwright(url, page_number)))
