import { createClient } from "@/lib/supabase/server";
import DashboardClient from "./DashboardClient";
import type { ProspectResponse } from "@/types/prospect";

export default async function DashboardPage() {
  const supabase = await createClient();
  const {
    data: { session },
  } = await supabase.auth.getSession();

  let initialProspects: ProspectResponse[] = [];

  if (session?.access_token) {
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const res = await fetch(`${apiUrl}/api/v1/prospects`, {
        headers: {
          Authorization: `Bearer ${session.access_token}`,
        },
        cache: "no-store",
      });
      if (res.ok) {
        initialProspects = await res.json();
      }
    } catch {
      // Backend may not be running yet — render empty state
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="mt-1 text-sm text-gray-500">
          Busca negocios locales sin web y genera propuestas personalizadas con IA.
        </p>
      </div>
      <DashboardClient initialProspects={initialProspects} />
    </div>
  );
}
