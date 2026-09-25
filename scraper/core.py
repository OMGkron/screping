import asyncio
from urllib.parse import quote_plus

from playwright.async_api import async_playwright

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"


def build_url(query: str) -> str:
    return f"https://www.google.com/maps/search/{quote_plus(query)}"


def clean_text(text: str) -> str:
    """Google Maps sering menaruh ikon di awal teks (misal 'icon\\nJl. Sudirman'),
    jadi ambil baris terakhir yang tidak kosong sebagai teks bersihnya."""
    parts = [p.strip() for p in text.split("\n") if p.strip()]
    return parts[-1] if parts else text.strip()


async def scrape_google_maps(query: str, limit: int = 50, headless: bool = True) -> list[dict]:
    """Scrape tempat dari Google Maps berdasarkan kata kunci. Return list of dict:
    {name, rating, address, phone, query}
    """
    url = build_url(query)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless, args=['--disable-blink-features=AutomationControlled'])
        context = await browser.new_context(user_agent=USER_AGENT, viewport={"width": 1280, "height": 720})
        page = await context.new_page()

        try:
            await page.goto(url, wait_until="commit", timeout=60000)
            await page.wait_for_selector('div[role="feed"]', timeout=30000)
            await page.wait_for_timeout(5000)

            panel_kiri = page.locator('div[role="feed"]')
            kartu = page.locator("a[href*='/maps/place/']")

            max_scroll = 60
            stagnan = 0
            jumlah_sebelumnya = 0

            for _ in range(max_scroll):
                await panel_kiri.evaluate("el => el.scrollBy(0, 3000)")
                await asyncio.sleep(4.5)

                jumlah_sekarang = await kartu.count()

                if jumlah_sekarang >= limit:
                    break

                if jumlah_sekarang == jumlah_sebelumnya:
                    stagnan += 1
                    if stagnan >= 3:
                        break
                else:
                    stagnan = 0

                jumlah_sebelumnya = jumlah_sekarang

            jumlah_terdeteksi = await kartu.count()

            link_unik = []
            for i in range(jumlah_terdeteksi):
                link = await kartu.nth(i).get_attribute("href")
                if link and link not in link_unik:
                    link_unik.append(link)

            daftar_data = []
            target_ambil = min(len(link_unik), limit)

            for i in range(target_ambil):
                try:
                    await page.goto(link_unik[i], wait_until="commit", timeout=60000)
                    await asyncio.sleep(3)

                    try:
                        nama = await page.locator("h1.DUwDvf").inner_text()
                    except Exception:
                        nama = "tidak ada nama"
                    try:
                        alamat = await page.locator('button[data-item-id="address"]').inner_text()
                        alamat = clean_text(alamat)
                    except Exception:
                        alamat = "tidak ada alamat"
                    try:
                        telepon = await page.locator('button[data-item-id^="phone:tel:"]').inner_text()
                        telepon = clean_text(telepon)
                    except Exception:
                        telepon = "tidak ada telepon"
                    try:
                        rating_element = page.locator("div.F7nice span").first
                        rating = await rating_element.inner_text()
                    except Exception:
                        rating = "0.0"

                    try:
                        rating_bersih = float(rating.replace(",", "."))
                    except Exception:
                        rating_bersih = 0.0

                    daftar_data.append({
                        "name": nama,
                        "rating": rating_bersih,
                        "address": alamat,
                        "phone": telepon,
                        "query": query,
                    })
                except Exception:
                    continue

            return daftar_data
        finally:
            await browser.close()
