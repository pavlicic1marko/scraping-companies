import asyncio

from playwright.sync_api import sync_playwright

def scrape_companies_with_playwright(base_url, page_number):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
        })

        url = f"{base_url}?page={page_number}"
        page.goto(url)

        page.wait_for_selector('#companyResults', state='attached')

        companies = []

        company_blocks = page.query_selector_all('#companyResults > div.col-md-12.data')

        for block in company_blocks:
            # Company name
            name_el = block.query_selector('div.col-md-6 a')
            name = name_el.inner_text().strip() if name_el else ''

            # Country
            country_div = block.query_selector('div.col-md-4')
            if country_div:
                page.evaluate('(el) => el.querySelectorAll(".show-mobile").forEach(d => d.remove())', country_div)
                country = country_div.inner_text().strip()
            else:
                country = ''

            # Sales revenue
            sales_div = block.query_selector('div.col-md-2.last')
            if sales_div:
                page.evaluate('(el) => el.querySelectorAll(".show-mobile").forEach(d => d.remove())', sales_div)
                sales = sales_div.inner_text().strip()
            else:
                sales = ''

            companies.append({
                'name': name,
                'country': country,
                'sales_revenue': sales,
            })

        browser.close()
        return companies


if __name__ == '__main__':
    url = 'https://www.dnb.com/business-directory/company-information.construction.rs.html'
    page_number = 1
    print(asyncio.run(scrape_companies_with_playwright(url,page_number)))