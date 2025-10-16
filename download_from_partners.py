import asyncio

from playwright.async_api import async_playwright

from Proxy import get_https_proxies


async def pretrazi_pkspartner(proxy,pojam:str):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, proxy=proxy)
        context = await browser.new_context(ignore_https_errors=True)
        page = await context.new_page()
        page.set_default_timeout(80000)
        await page.set_extra_http_headers({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"})
        await page.goto("https://pretraga.cubepartner.rs/sr", wait_until="load", timeout=20000)
        container = page.get_by_role("heading", name="Pretraživanje kompanija").locator("xpath=..")

        # klikni na dugme po vidljivom imenu
        # Ako iz bilo kog razloga heading lokator ne uspe, fallback na CSS (sa escapovanjem [])
        if not await container.count():
            container = page.locator("div.max-w-\\[640px\\].text-center.mx-auto")

        # Unesi pojam u prvi input u okviru kontejnera
        await container.locator("input").first.fill(pojam)

        # Klik na dugme "PRETRAŽI" (prvo pokušaj preko ARIA role, pa fallback na tekst)
        try:
            await container.get_by_role("button", name="PRETRAŽI").click()
        except Exception:
            await container.locator("button:has-text('PRETRAŽI')").click()

        # 3) Sačekaj da se pojave rezultati
        # Ako znaš tačan selektor, koristi ga (pretpostavka iz tvog HTML-a: #companyResults)
        await page.wait_for_load_state("networkidle")
        await page.wait_for_selector("#companyResults", timeout=60_000)

