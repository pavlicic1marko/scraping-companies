import sys
import asyncio
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

async def check_page_status(url: str, timeout: int = 10000):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        try:
            response = await page.goto(url, timeout=timeout)
            if response and response.ok:
                print(f"[✅] Page is up! Status: {response.status} ({response.status_text})")
            else:
                print(f"[⚠️] Page returned non-OK status: {response.status if response else 'No response'}")
        except PlaywrightTimeout:
            print("[❌] Page did not respond in time (timeout).")
        except Exception as e:
            print(f"[❌] Error while trying to load the page: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    url_to_check = 'https://gradjevinski-dnevnik.com/'
    asyncio.run(check_page_status(url_to_check))