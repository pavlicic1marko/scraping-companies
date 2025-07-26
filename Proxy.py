import asyncio
import random

from playwright.async_api import async_playwright

def format_proxies(proxy_list):
    proxies = []
    for ip, port in proxy_list:
        proxy_entry = {
            "server": f"http://{ip}:{port}",
        }
        proxies.append(proxy_entry)

        #return only for ports 80 and 8080
        filtered = [
            proxy for proxy in proxies
            if proxy['server'].endswith(':80') or proxy['server'].endswith(':8080')
        ]
    return filtered

async def get_https_proxies():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        url='https://free-proxy-list.net/'
        await page.goto(url, wait_until='load')

        # Wait for the proxy table to load
        await page.wait_for_selector('.fpl-list table')

        rows = await page.query_selector_all('.fpl-list table tbody tr')

        https_proxies = []
        for row in rows:
            # Get the 'Https' column (7th column, index 6)
            https_td = await row.query_selector('td:nth-child(7)')
            https_text = (await https_td.text_content()).strip().lower() if https_td else ''

            if https_text == 'yes':
                ip_td = await row.query_selector('td:nth-child(1)')
                port_td = await row.query_selector('td:nth-child(2)')

                ip = (await ip_td.text_content()).strip() if ip_td else ''
                port = (await port_td.text_content()).strip() if port_td else ''

                https_proxies.append((ip, port))
                if len(https_proxies) == 15:
                    break

        await browser.close()
        https_proxies=format_proxies(https_proxies)
        random_proxy = https_proxies[0]
        print(https_proxies)
        print("proxy to use:",random_proxy)
        return random_proxy

if __name__ == '__main__':
    print(asyncio.run(get_https_proxies()))

