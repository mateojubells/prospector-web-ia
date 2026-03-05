"use client";

import { useRouter } from "next/navigation";
import useSWR from "swr";
import { getProspects } from "@/lib/api-client";
import type { ProspectResponse } from "@/types/prospect";

const STATUS_BADGES: Record<
  string,
  { label: string; classes: string; spinner?: boolean }
> = {
  new: {
    label: "Nuevo",
    classes: "bg-gray-100 text-gray-700",
  },
  enriching: {
    label: "Enriqueciendo",
    classes: "bg-blue-100 text-blue-700",
    spinner: true,
  },
  prompt_generated: {
    label: "Prompt listo",
    classes: "bg-amber-100 text-amber-700",
  },
  demo_uploaded: {
    label: "Demo subida",
    classes: "bg-purple-100 text-purple-700",
  },
  contacted: {
    label: "Contactado",
    classes: "bg-green-100 text-green-700",
  },
  error: {
    label: "Error",
    classes: "bg-red-100 text-red-700",
  },
};

function StatusBadge({ status }: { status: string }) {
  const badge = STATUS_BADGES[status] || STATUS_BADGES.new;
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium ${badge.classes}`}
    >
      {badge.spinner && (
        <svg
          className="h-3 w-3 animate-spin"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
          />
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
          />
        </svg>
      )}
      {badge.label}
    </span>
  );
}

interface Props {
  initialData: ProspectResponse[];
  refreshKey: number;
}

export default function ProspectsTable({ initialData, refreshKey }: Props) {
  const router = useRouter();

  const { data: prospects } = useSWR<ProspectResponse[]>(
    ["prospects", refreshKey],
    () => getProspects(),
    {
      fallbackData: initialData,
      refreshInterval: (data) => {
        // Poll every 5 s if any prospect is currently enriching
        const hasEnriching = data?.some((p) => p.status === "enriching");
        return hasEnriching ? 5000 : 0;
      },
      revalidateOnFocus: true,
    }
  );

  if (!prospects || prospects.length === 0) {
    return (
      <div className="mt-6 rounded-xl bg-white p-10 text-center shadow-md">
        <p className="text-gray-500">
          No hay prospectos todavía. Inicia una prospección para empezar.
        </p>
      </div>
    );
  }

  return (
    <div className="mt-6 overflow-hidden rounded-xl bg-white shadow-md">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                Nombre
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                Dirección
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                Web actual
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                Estado
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                Fecha
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200 bg-white">
            {prospects.map((p) => (
              <tr
                key={p.id}
                onClick={() => router.push(`/dashboard/prospects/${p.id}`)}
                className="cursor-pointer transition-colors hover:bg-gray-50"
              >
                <td className="whitespace-nowrap px-6 py-4 text-sm font-medium text-gray-900">
                  {p.name}
                </td>
                <td className="max-w-xs truncate px-6 py-4 text-sm text-gray-500">
                  {p.address || "—"}
                </td>
                <td className="max-w-[200px] truncate px-6 py-4 text-sm text-gray-500">
                  {p.website ? (
                    <a
                      href={p.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:underline"
                      onClick={(e) => e.stopPropagation()}
                    >
                      {p.website}
                    </a>
                  ) : (
                    <span className="text-gray-400">Sin web</span>
                  )}
                </td>
                <td className="whitespace-nowrap px-6 py-4 text-sm">
                  <StatusBadge status={p.status} />
                </td>
                <td className="whitespace-nowrap px-6 py-4 text-sm text-gray-500">
                  {new Date(p.created_at).toLocaleDateString("es-ES")}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
