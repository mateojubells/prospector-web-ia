import { createClient } from "@/lib/supabase/server";
import { notFound } from "next/navigation";
import ProspectDetailView from "./ProspectDetailView";
import type { ProspectResponse } from "@/types/prospect";

interface Props {
  params: Promise<{ id: string }>;
}

export default async function ProspectDetailPage({ params }: Props) {
  const { id } = await params;
  const supabase = await createClient();
  const {
    data: { session },
  } = await supabase.auth.getSession();

  if (!session?.access_token) {
    notFound();
  }

  let prospect: ProspectResponse | null = null;

  try {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const res = await fetch(`${apiUrl}/api/v1/prospects/${id}`, {
      headers: {
        Authorization: `Bearer ${session.access_token}`,
      },
      cache: "no-store",
    });

    if (res.status === 404) {
      notFound();
    }

    if (res.ok) {
      prospect = await res.json();
    }
  } catch {
    notFound();
  }

  if (!prospect) {
    notFound();
  }

  return <ProspectDetailView initialProspect={prospect} />;
}
