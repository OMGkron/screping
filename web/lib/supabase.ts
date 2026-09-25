import { createClient } from "@supabase/supabase-js";

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!;

export const supabase = createClient(supabaseUrl, supabaseAnonKey);

export type Business = {
  id: string;
  name: string;
  rating: number | null;
  address: string | null;
  phone: string | null;
  query: string | null;
  source: string;
  created_at: string;
};
