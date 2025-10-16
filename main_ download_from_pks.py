import asyncio

from Proxy import get_https_proxies
from download_from_partners import pretrazi_pkspartner

proxy = asyncio.run(get_https_proxies())

pojam = "MILINKOVIC COMPANY"
rezultati = asyncio.run(pretrazi_pkspartner(proxy, pojam))