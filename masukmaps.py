import asyncio
import sys
from playwright.async_api import async_playwright
import pandas as pd

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

async def run_masukmaps():

   user_agent_asli = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
   print(f"[*] User Agent asli: {user_agent_asli}")
   async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args =['--disable-blink-features=AutomationControlled'])

        context = await browser.new_context(user_agent=user_agent_asli, viewport={"width": 1280, "height": 720})

        page = await context.new_page()
        # Trik Pro: Blokir semua gambar dan font agar tidak di-download oleh bot
        # await page.route("**/*.{png,jpg,jpeg,gif,webp,svg,woff,woff2,ttf}", lambda route: route.abort())
        url = "https://www.google.com/maps/search/cafe+di+semarang/@-6.9311795,110.4336253,24330m/data=!3m1!1e3!4m2!2m1!6e5?entry=ttu&g_ep=EgoyMDI2MDYxMC4wIKXMDSoASAFQAw%3D%3D"
        try:
            print("[*] Mengunjungi google maps dengan identitas acak...")
            await page.goto(url, wait_until="commit", timeout=60000)

            print("[*] Menunggu daftar cafe muncul...")
            await page.wait_for_selector('div[role="feed"]', timeout=30000)

            await page.wait_for_timeout(5000)

            panel_kiri = page.locator('div[role="feed"]')

            print("[*] memulai scroll otomatis pada panel kiri...")
            for i in range(15):
                await panel_kiri.evaluate("el => el.scrollBy(0, 3000)")
                print(f"   scroll ke-{i+1} selesai, menunggu data baru di muat...")
                await asyncio.sleep(4.5)

            kartu_cafe = page.locator("a[href*='/maps/place/']")
            jumlah_terdeteksi = await kartu_cafe.count()

            print(f"\n[!] berhasil! total cafe yang terdeteksi setelah scroll: {jumlah_terdeteksi}")

            print("[*] Menyaring link cafe agar tidak duplikat...")
            link_unik = []
            for i in range(jumlah_terdeteksi):
                link = await kartu_cafe.nth(i).get_attribute("href")
                if link and link not in link_unik:
                    link_unik.append(link)

            print(f"[!] ditemukan {len(link_unik)} cafe unik setelah di saring.")

            print("[*] Memulai proses klik dan ekstraksi data detail...")
            daftar_data = []

            target_ambil = min(len(link_unik), 50)

            for i in range(target_ambil):
                try:
                    url_cafe = link_unik[i]
                    print(f"[*] Memproses cafe ke-{i+1} dari {target_ambil}...")

                    await page.goto(url_cafe, wait_until="commit", timeout=60000)

                    await asyncio.sleep(3)

                    try:
                        nama = await page.locator("h1.DUwDvf").inner_text()
                    except:
                        nama = "tidak ada nama"
                    try:
                        alamat = await page.locator('button[data-item-id="address"]').inner_text()
                        alamat = alamat.replace("", "").strip()
                    except:
                        alamat = "tidak ada alamat"
                    try:
                        telepon = await page.locator('button[data-item-id^="phone:tel:"]').inner_text()
                    except:
                        telepon = "tidak ada telepon"
                    try:
                        rating_element = page.locator("div.F7nice span").first
                        rating = await rating_element.inner_text()

                        review_element = page.locator("div.F7nice").first
                        review_raw = await review_element.inner_text()

                        review = review_raw.split("(")[-1].replace(")", "").strip()
                    except Exception as e:
                        rating = "0.0"
                        review = "0"

                    try:
                        rating_bersih = float(rating.replace(",","."))
                    except:
                        rating_bersih = 0.0

                    daftar_data.append({
                        "No": i + 1,
                        "Nama Cafe": nama,
                        "Rating": rating_bersih,
                        "Alamat": alamat,
                        "Telepon": telepon
                    })
                    print(f"[V] Berhasil menyalin {nama}")
                except Exception as e:
                    print(f"[X] Gagal mengambil detail ke-{i+1}: {e}")
                    continue

            if daftar_data:
                df = pd.DataFrame(daftar_data)
                nama_file = "Result_Daftar_Cafe_Semarang.xlsx"

                writer = pd.ExcelWriter(nama_file, engine='xlsxwriter')
                df.to_excel(writer, index=False, sheet_name='DataCafe')

                workbook = writer.book
                worksheet = writer.sheets['DataCafe']

                for idx, col in enumerate(df.columns):
                    max_len = df[col].astype(str).str.len().max()
                    worksheet.set_column(idx, idx, max_len + 5)

                writer.close()
                print(f"\n[V] SUKSES BESAR! file 'Result_Daftar_Cafe_Semarang.xlsx' berhasil dibuat dengan {len(daftar_data)} data cafe.")
            else:
                print("[X] Data kosong! gagal menyimpan ke excel.")

        except Exception as e:
            print(f"error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(run_masukmaps())
