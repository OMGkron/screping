import argparse
import asyncio
import json
import re
import sys
from pathlib import Path

import pandas as pd

from core import scrape_google_maps


def parse_args():
    parser = argparse.ArgumentParser(description="Scrape data tempat dari Google Maps berdasarkan kata kunci.")
    parser.add_argument("query", nargs="?", help='Kata kunci pencarian, misal: "cafe di semarang"')
    parser.add_argument("--limit", type=int, default=50, help="Jumlah maksimal data yang diambil (default: 50)")
    parser.add_argument("--headless", action="store_true", help="Jalankan browser tanpa tampilan (untuk server/tanpa display)")
    parser.add_argument("--out", default=None, help="Nama file Excel output (default: dibuat otomatis dari kata kunci)")
    parser.add_argument("--json-out", default=None, help="Kalau diisi, hasil juga disimpan sebagai JSON di path ini")
    return parser.parse_args()


def slugify(text: str) -> str:
    text = re.sub(r"[^\w\s-]", "", text.strip().lower())
    return re.sub(r"[\s-]+", "_", text) or "hasil"


def save_excel(data: list[dict], out_path: str):
    df = pd.DataFrame(data)
    df.rename(columns={
        "name": "Nama", "rating": "Rating", "address": "Alamat",
        "phone": "Telepon", "query": "Query",
    }, inplace=True)
    df.insert(0, "No", range(1, len(df) + 1))

    writer = pd.ExcelWriter(out_path, engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name='Data')

    worksheet = writer.sheets['Data']
    for idx, col in enumerate(df.columns):
        max_len = df[col].astype(str).str.len().max()
        worksheet.set_column(idx, idx, max_len + 5)

    writer.close()


def main():
    args = parse_args()

    query = args.query
    if not query:
        query = input("Masukkan kata kunci pencarian (misal: cafe di semarang): ").strip()

    if not query:
        print("[X] Kata kunci tidak boleh kosong.")
        sys.exit(1)

    print(f"[*] Kata kunci: {query}")
    data = asyncio.run(scrape_google_maps(query=query, limit=args.limit, headless=args.headless))

    if not data:
        print("[X] Data kosong! gagal menyimpan ke excel.")
        return

    out_path = args.out or f"Result_{slugify(query)}.xlsx"
    save_excel(data, out_path)
    print(f"\n[V] SUKSES! file '{out_path}' berhasil dibuat dengan {len(data)} data.")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(data, ensure_ascii=False, indent=2))
        print(f"[V] JSON juga disimpan di '{args.json_out}'.")


if __name__ == "__main__":
    main()
