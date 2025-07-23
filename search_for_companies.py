## Getting company information from companywall
from playwright.async_api import async_playwright
import urllib.parse
proxy = {'server': 'http://45.133.74.101:8888'}

async def get_first_company_link(company_name: str) -> str | None:
    base_url = "https://www.companywall.rs/pretraga"
    query_params = {
        "n": company_name,
    }
    search_url = base_url + "?" + urllib.parse.urlencode(query_params)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, proxy=proxy)
        context = await browser.new_context(ignore_https_errors=True)  # <-- ignore SSL errors here
        page = await context.new_page()
        await page.goto(search_url, wait_until="load", timeout=60000)

        # Wait for the tabContent element containing search results
        await page.wait_for_selector("#tabContent")

        # Select the first <a> inside the first panel with the search result link
        first_link = await page.eval_on_selector(
            '#tabContent section.panel h3.text-uppercase a',
            'el => el.getAttribute("href")'
        )

        await browser.close()
        return first_link


# Example usage:
import asyncio

company = "CCFG DOO"
link = asyncio.run(get_first_company_link(company))
print(link)