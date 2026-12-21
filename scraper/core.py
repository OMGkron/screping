import asyncio
from typing import Awaitable, Callable, Optional
from urllib.parse import quote_plus

from playwright.async_api import async_playwright

# Batas waktu (ms) untuk kolom yang boleh kosong. Default Playwright 30 detik membuat
# setiap kolom yang tidak ada (misal telepon) menahan scraping selama 30 detik.
FIELD_TIMEOUT_MS = 2000
# Nama tempat (h1) biasanya muncul paling lambat, jadi diberi waktu sedikit lebih lama.
NAME_TIMEOUT_MS = 10000

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"


def build_url(query: str) -> str:
    # hl=id&gl=id: minta hasil untuk wilayah Indonesia. Tanpa ini, dari server di luar negeri
    # (misal GitHub Actions) Google memperbesar peta ke satu titik kecil dan hanya memberi
    # beberapa tempat, sementara dari IP Indonesia hasilnya puluhan.
    return f"https://www.google.com/maps/search/{quote_plus(query)}?hl=id&gl=id"


def clean_text(text: str) -> str:
    """Google Maps sering menaruh ikon di awal teks (misal 'icon\\nJl. Sudirman'),
    jadi ambil baris terakhir yang tidak kosong sebagai teks bersihnya."""
    parts = [p.strip() for p in text.split("\n") if p.strip()]
    return parts[-1] if parts else text.strip()


async def scrape_google_maps(
    query: str,
    limit: int = 50,
    headless: bool = True,
    on_item: Optional[Callable[[dict], Awaitable[None]]] = None,
) -> list[dict]:
    """Scrape tempat dari Google Maps berdasarkan kata kunci. Return list of dict:
    {name, rating, address, phone, query}

    on_item (opsional) dipanggil untuk setiap tempat begitu datanya didapat, supaya
    pemanggil bisa menyimpan hasil sedikit demi sedikit, tidak menunggu semuanya selesai.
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
                print(f"[scroll] {jumlah_sekarang} tempat terlihat", flush=True)

                if jumlah_sekarang >= limit:
                    print("[scroll] berhenti: limit tercapai", flush=True)
                    break

                if jumlah_sekarang == jumlah_sebelumnya:
                    stagnan += 1
                    if stagnan >= 3:
                        print("[scroll] berhenti: jumlah tidak bertambah 3x berturut-turut", flush=True)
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

            print(f"[scroll] {len(link_unik)} link unik ditemukan", flush=True)
            daftar_data = []
            dilewati = {"tutup permanen": 0, "error": 0}

            for i, url_tempat in enumerate(link_unik):
                if len(daftar_data) >= limit:
                    break
                try:
                    await page.goto(url_tempat, wait_until="commit", timeout=60000)
                    await asyncio.sleep(3)

                    body_text = (await page.inner_text("body", timeout=NAME_TIMEOUT_MS)).lower()
                    if "tutup permanen" in body_text or "permanently closed" in body_text:
                        dilewati["tutup permanen"] += 1
                        continue

                    try:
                        nama = await page.locator("h1.DUwDvf").inner_text(timeout=NAME_TIMEOUT_MS)
                    except Exception:
                        nama = "tidak ada nama"
                    try:
                        alamat = await page.locator('button[data-item-id="address"]').inner_text(timeout=FIELD_TIMEOUT_MS)
                        alamat = clean_text(alamat)
                    except Exception:
                        alamat = "tidak ada alamat"
                    try:
                        telepon = await page.locator('button[data-item-id^="phone:tel:"]').inner_text(timeout=FIELD_TIMEOUT_MS)
                        telepon = clean_text(telepon)
                    except Exception:
                        telepon = "tidak ada telepon"
                    try:
                        rating_element = page.locator("div.F7nice span").first
                        rating = await rating_element.inner_text(timeout=FIELD_TIMEOUT_MS)
                    except Exception:
                        rating = "0.0"

                    try:
                        rating_bersih = float(rating.replace(",", "."))
                    except Exception:
                        rating_bersih = 0.0

                    item = {
                        "name": nama,
                        "rating": rating_bersih,
                        "address": alamat,
                        "phone": telepon,
                        "query": query,
                    }
                    daftar_data.append(item)
                except Exception as e:
                    dilewati["error"] += 1
                    print(f"[detail] gagal membuka tempat: {e!r:.200}", flush=True)
                    continue

                # Di luar try supaya error saat menyimpan tidak tertelan diam-diam.
                if on_item:
                    await on_item(item)

            print(f"[detail] {len(daftar_data)} tempat diambil, dilewati: {dilewati}", flush=True)
            return daftar_data
        finally:
            await browser.close()
