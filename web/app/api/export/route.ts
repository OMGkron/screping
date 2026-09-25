import { NextRequest, NextResponse } from "next/server";
import ExcelJS from "exceljs";
import { supabase } from "@/lib/supabase";

export async function GET(req: NextRequest) {
  const query = req.nextUrl.searchParams.get("query");

  let dbQuery = supabase.from("businesses").select("*").order("created_at", { ascending: false });
  if (query) dbQuery = dbQuery.eq("query", query);

  const { data, error } = await dbQuery;
  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  const workbook = new ExcelJS.Workbook();
  const sheet = workbook.addWorksheet("Data");

  sheet.columns = [
    { header: "Nama", key: "name", width: 30 },
    { header: "Rating", key: "rating", width: 10 },
    { header: "Alamat", key: "address", width: 40 },
    { header: "Telepon", key: "phone", width: 20 },
    { header: "Kata Kunci", key: "query", width: 25 },
    { header: "Dibuat", key: "created_at", width: 22 },
  ];

  for (const row of data ?? []) {
    sheet.addRow(row);
  }

  const buffer = await workbook.xlsx.writeBuffer();

  return new NextResponse(buffer, {
    headers: {
      "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
      "Content-Disposition": `attachment; filename="businesses${query ? `_${query.replace(/\s+/g, "_")}` : ""}.xlsx"`,
    },
  });
}
