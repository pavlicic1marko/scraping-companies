import asyncio

from playwright.async_api import async_playwright
import urllib.parse

async def get_first_company_data(company_name: str, proxy) -> dict | None:
    base_url = "https://www.companywall.rs/pretraga"
    query_params = {
        "n": company_name,
    }
    search_url = base_url + "?" + urllib.parse.urlencode(query_params)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, proxy=proxy,args=["--start-maximized"])
        context = await browser.new_context(ignore_https_errors=True,no_viewport=True)  # <-- ignore SSL errors here
        page = await context.new_page()
        page.set_default_timeout(90000)

        await page.set_extra_http_headers({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.5735.198 Safari/537.36"},)
        await page.goto(search_url, wait_until="load", timeout=120000)

        # Wait for the tabContent element containing search results
        await page.wait_for_selector("#tabContent")

        # click on link
        await page.click('#tabContent section.panel h3.text-uppercase a')

        keys_to_find = [
            "Broj zaposlenih",
            "Ukupni prihodi",
            "Ukupni rashodi",
            "Neto dobitak/gubitak",
            "Kapital",
            "Obrtna imovina",
            "Kratkoročne obaveze",
            "Dugoročne obaveze",
            "Ebitda",
            "Prosečna bruto plata po zaposlenom",
            "Naziv",
            "PIB",
            "MB",
            "Datum osnivanja",
            "Delatnost",
            "Veličina preduzeća",
            # kontakt podaci
            "Telefon",
            "Email",
            "Vlasnik",
            "Zastupnik",
            "WEB",
        ]

        results = {key: None for key in keys_to_find}

        await page.wait_for_selector("#main-content")

        rows = await page.query_selector_all("#main-content tr.hoverable")
        for row in rows:
            label_span = await row.query_selector("td:first-child span")
            if not label_span:
                continue
            label_text = (await label_span.text_content()).strip()
            if label_text in keys_to_find:
                # get all data cells with year in data-title attribute
                data_tds = await row.query_selector_all("td.text-right[data-title]")

                latest_td = None
                latest_year = -1
                for td in data_tds:
                    year_str = await td.get_attribute("data-title")
                    try:
                        year = int(year_str)
                        if year > latest_year:
                            latest_year = year
                            latest_td = td
                    except:
                        continue

                if latest_td:
                    value = await latest_td.text_content()
                    results[label_text] = value.strip() if value else None

        await page.wait_for_selector("#business-summary-collapse")

        # Get all <dt> elements and their corresponding <dd> siblings
        dt_elements = await page.query_selector_all("#business-summary-collapse dl dt")

        for dt in dt_elements:
            label = (await dt.text_content()).strip()
            if label in keys_to_find:
                # Get the sibling <dd> element that follows this <dt>
                dd = await dt.evaluate_handle("el => el.nextElementSibling")
                if dd:
                    value = (await dd.text_content()).strip()
                    results[label] = value

        # --- PARSIRANJE KONTAKT PODATAKA (Telefon, Email, Vlasnik, Zastupnik) ---
        contact_section = await page.query_selector("section.panel:has-text('Kontakti')")
        if contact_section:
            dt_elements = await contact_section.query_selector_all("dt")
            for dt in dt_elements:
                label = (await dt.inner_text()).strip().lower()
                dd = await dt.evaluate_handle("el => el.nextElementSibling")
                if dd:
                    value = (await dd.inner_text()).strip()

                    if "tel" in label:
                        results["Telefon"] = value
                    elif "e-mail" in label:
                        results["Email"] = value
                    elif "vlasnik" in label:
                        results["Vlasnik"] = value
                    elif "zastupnik" in label:
                        results["Zastupnik"] = value

        #cleanup
        suffix = "\n Prikaži sve"
        email = results.get("Email", "")
        if email != None:
            if email.endswith(suffix):
                results["Email"] = email[:-len(suffix)]

        await asyncio.sleep(3)
        await browser.close()
        print(results)
    return results


