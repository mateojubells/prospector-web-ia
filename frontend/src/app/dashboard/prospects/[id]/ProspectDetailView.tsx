"use client";

import { useState, useEffect, useCallback, useRef, type ChangeEvent } from "react";
import { useRouter } from "next/navigation";
import {
  generatePrompt,
  uploadHtml,
  sendEmail,
  getProspect,
  deleteProspect,
} from "@/lib/api-client";
import type { ProspectResponse, GeneratePromptResponse } from "@/types/prospect";

// ---------------------------------------------------------------------------
// Status badge (reused from table, duplicated here for self-containment)
// ---------------------------------------------------------------------------

const STATUS_CONFIG: Record<
  string,
  { label: string; classes: string; spinner?: boolean }
> = {
  new: { label: "Nuevo", classes: "bg-gray-100 text-gray-700" },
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
  contacted: { label: "Contactado", classes: "bg-green-100 text-green-700" },
  error: { label: "Error", classes: "bg-red-100 text-red-700" },
};

function StatusBadge({ status }: { status: string }) {
  const cfg = STATUS_CONFIG[status] || STATUS_CONFIG.new;
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-medium ${cfg.classes}`}
    >
      {cfg.spinner && (
        <svg
          className="h-3.5 w-3.5 animate-spin"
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
      {cfg.label}
    </span>
  );
}

// ---------------------------------------------------------------------------
// HTML Uploader sub-component
// ---------------------------------------------------------------------------

function HTMLUploader({
  prospectId,
  onSuccess,
}: {
  prospectId: string;
  onSuccess: (p: ProspectResponse) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function handleFileChange(e: ChangeEvent<HTMLInputElement>) {
    const selected = e.target.files?.[0] ?? null;
    setFile(selected);
    setError(null);
  }

  async function handleUpload() {
    if (!file) return;
    setUploading(true);
    setError(null);

    try {
      const updated = await uploadHtml(prospectId, file);
      onSuccess(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="space-y-3">
      <h4 className="text-sm font-semibold text-gray-700">
        Subir HTML de la demo
      </h4>
      <div className="flex items-center gap-3">
        <label className="cursor-pointer rounded-lg border border-dashed border-gray-300 px-4 py-2 text-sm text-gray-600 hover:border-blue-400 hover:text-blue-600">
          {file ? file.name : "Seleccionar archivo .html"}
          <input
            type="file"
            accept=".html"
            onChange={handleFileChange}
            className="hidden"
          />
        </label>
        <button
          onClick={handleUpload}
          disabled={!file || uploading}
          className="inline-flex items-center rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {uploading ? (
            <>
              <svg
                className="-ml-1 mr-2 h-4 w-4 animate-spin"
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
              Desplegando...
            </>
          ) : (
            "Subir y Desplegar Demo"
          )}
        </button>
      </div>
      {error && <p className="text-sm text-red-600">{error}</p>}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Data quality indicator sub-component
// ---------------------------------------------------------------------------

const ALL_SOURCES = [
  { key: "google_maps", label: "Google Maps" },
  { key: "google_reviews", label: "Reseñas" },
  { key: "vision_ai", label: "Análisis visual" },
  { key: "instagram", label: "Instagram" },
  { key: "facebook", label: "Facebook" },
  { key: "treatwell", label: "Treatwell" },
  { key: "booksy", label: "Booksy" },
  { key: "fresha", label: "Fresha" },
  { key: "web_propia", label: "Web propia" },
];

function DataQualityIndicator({ prospect }: { prospect: ProspectResponse }) {
  const score = prospect.data_quality_score ?? 0;
  const sources = prospect.sources_used ?? [];
  const enriched = (prospect.enriched_data ?? {}) as Record<string, unknown>;
  const [open, setOpen] = useState(false);

  // Color based on score
  const barColor =
    score > 70
      ? "bg-green-500"
      : score >= 40
        ? "bg-amber-500"
        : "bg-red-500";
  const textColor =
    score > 70
      ? "text-green-700"
      : score >= 40
        ? "text-amber-700"
        : "text-red-700";

  // Counts
  const servicesCount = Array.isArray((enriched as Record<string, unknown>).services_real)
    ? (enriched.services_real as unknown[]).length
    : 0;
  const reviewsCount = (
    (enriched.reviews_data as Record<string, unknown>)?.real_reviews as unknown[] | undefined
  )?.length ?? 0;
  const photosCount = prospect.photo_urls?.length ?? 0;
  const hasInstagram = sources.includes("instagram");
  const hasFacebook = sources.includes("facebook");

  return (
    <div className="space-y-3 rounded-lg border border-gray-200 bg-gray-50 p-4">
      {/* Progress bar */}
      <div className="flex items-center gap-3">
        <div className="h-3 flex-1 overflow-hidden rounded-full bg-gray-200">
          <div
            className={`h-full rounded-full transition-all ${barColor}`}
            style={{ width: `${Math.min(score, 100)}%` }}
          />
        </div>
        <span className={`text-sm font-semibold ${textColor}`}>
          {score}% datos reales
        </span>
      </div>

      {/* Sources row */}
      <div className="flex flex-wrap gap-2 text-xs">
        <span className="font-medium text-gray-500">Fuentes:</span>
        {ALL_SOURCES.map((s) => {
          const active = sources.includes(s.key);
          return (
            <span
              key={s.key}
              className={
                active
                  ? "rounded bg-green-100 px-1.5 py-0.5 text-green-700"
                  : "rounded bg-gray-100 px-1.5 py-0.5 text-gray-400 line-through"
              }
            >
              {s.label} {active ? "✓" : "✗"}
            </span>
          );
        })}
      </div>

      {/* Collapsible detail */}
      <button
        onClick={() => setOpen(!open)}
        className="text-xs font-medium text-blue-600 hover:text-blue-800"
      >
        {open ? "▾ Ocultar resumen" : "▸ Ver resumen de datos encontrados"}
      </button>
      {open && (
        <div className="grid grid-cols-2 gap-2 text-xs text-gray-700 sm:grid-cols-4">
          <div className="rounded bg-white p-2 text-center shadow-sm">
            <div className="text-lg font-bold text-gray-900">{servicesCount}</div>
            <div>Servicios reales</div>
          </div>
          <div className="rounded bg-white p-2 text-center shadow-sm">
            <div className="text-lg font-bold text-gray-900">{reviewsCount}</div>
            <div>Reseñas reales</div>
          </div>
          <div className="rounded bg-white p-2 text-center shadow-sm">
            <div className="text-lg font-bold text-gray-900">{photosCount}</div>
            <div>Fotos analizadas</div>
          </div>
          <div className="rounded bg-white p-2 text-center shadow-sm">
            <div className="text-lg font-bold text-gray-900">
              {hasInstagram ? "✓" : "✗"} / {hasFacebook ? "✓" : "✗"}
            </div>
            <div>Instagram / Facebook</div>
          </div>
        </div>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// Main prospect detail view
// ---------------------------------------------------------------------------

interface Props {
  initialProspect: ProspectResponse;
}

export default function ProspectDetailView({ initialProspect }: Props) {
  const router = useRouter();
  const [prospect, setProspect] = useState<ProspectResponse>(initialProspect);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // Polling for the 'enriching' state
  const pollStatus = useCallback(async () => {
    try {
      const updated = await getProspect(prospect.id);
      setProspect(updated);
      if (updated.status !== "enriching") {
        if (pollingRef.current) {
          clearInterval(pollingRef.current);
          pollingRef.current = null;
        }
      }
    } catch {
      // Ignore polling errors
    }
  }, [prospect.id]);

  useEffect(() => {
    if (prospect.status === "enriching" && !pollingRef.current) {
      pollingRef.current = setInterval(pollStatus, 3000);
    }
    return () => {
      if (pollingRef.current) {
        clearInterval(pollingRef.current);
        pollingRef.current = null;
      }
    };
  }, [prospect.status, pollStatus]);

  // ---- Actions ----

  async function handleGeneratePrompt() {
    setIsLoading(true);
    setError(null);
    try {
      const result: GeneratePromptResponse = await generatePrompt(prospect.id);
      setProspect(result.prospect);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate prompt");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleSendEmail() {
    setIsLoading(true);
    setError(null);
    try {
      await sendEmail(prospect.id);
      const updated = await getProspect(prospect.id);
      setProspect(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send email");
    } finally {
      setIsLoading(false);
    }
  }

  async function handleDelete() {
    if (!confirm("¿Seguro que quieres eliminar este prospecto?")) return;
    try {
      await deleteProspect(prospect.id);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  }

  async function handleCopyPrompt() {
    if (!prospect.generated_prompt) return;
    await navigator.clipboard.writeText(prospect.generated_prompt);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  function handleUpdate(updated: ProspectResponse) {
    setProspect(updated);
  }

  async function handleRetry() {
    setError(null);
    // Reset to 'new' — we need to do a manual update via the API
    // For simplicity we call generate-prompt on prospects that errored on enrichment
    // The backend will need the status to be 'new', so we'd need a reset endpoint.
    // As a pragmatic solution, we reload and let the user re-trigger.
    setProspect({ ...prospect, status: "new", status_message: null });
  }

  // ---- Render helpers ----

  function renderActionPanel() {
    switch (prospect.status) {
      // ======================= NEW =======================
      case "new":
        return (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-900">
              Listo para enriquecer
            </h3>
            <p className="text-sm text-gray-600">
              Pulsa el botón para que la IA analice el negocio, recopile datos y
              genere un prompt para crear la demo web.
            </p>
            <button
              onClick={handleGeneratePrompt}
              disabled={isLoading}
              className="inline-flex items-center rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-blue-700 disabled:opacity-50"
            >
              {isLoading ? (
                <>
                  <svg
                    className="-ml-1 mr-2 h-4 w-4 animate-spin"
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
                  Enriqueciendo datos...
                </>
              ) : (
                "⚡ Generar Prompt con IA"
              )}
            </button>
          </div>
        );

      // ===================== ENRICHING =====================
      case "enriching":
        return (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-900">
              Analizando negocio...
            </h3>
            <div className="flex items-center gap-3">
              <svg
                className="h-6 w-6 animate-spin text-blue-600"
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
              <p className="text-sm text-gray-600">
                La IA está analizando el negocio, recopilando datos de redes
                sociales y generando el prompt. Esto puede tardar unos
                segundos...
              </p>
            </div>
            <div className="h-2 w-full overflow-hidden rounded-full bg-blue-100">
              <div className="h-full animate-pulse rounded-full bg-blue-500" style={{ width: "60%" }} />
            </div>
          </div>
        );

      // ================ PROMPT_GENERATED ================
      case "prompt_generated":
        return (
          <div className="space-y-6">
            <h3 className="text-lg font-semibold text-gray-900">
              Prompt listo para generar la demo
            </h3>

            {/* Data quality indicator */}
            <DataQualityIndicator prospect={prospect} />

            {/* Low quality warning */}
            {(prospect.data_quality_score ?? 0) < 40 && (
              <div className="rounded-lg border border-amber-300 bg-amber-50 p-4">
                <p className="text-sm text-amber-800">
                  ⚠️ Pocos datos reales encontrados. La demo puede ser genérica.
                  Considera buscar manualmente más información antes de continuar.
                </p>
              </div>
            )}

            {/* Instructions */}
            <div className="rounded-lg border border-blue-200 bg-blue-50 p-4">
              <p className="text-sm text-blue-800">
                <strong>Instrucciones:</strong> Copia este prompt y pégalo en
                Claude (VS Code, claude.ai o tu cliente preferido) para generar
                el HTML de la landing page de demo.
              </p>
            </div>

            {/* Prompt block */}
            <div className="relative">
              <pre className="max-h-96 overflow-auto rounded-lg bg-gray-900 p-4 text-sm leading-relaxed text-gray-100">
                {prospect.generated_prompt}
              </pre>
              <button
                onClick={handleCopyPrompt}
                className="absolute right-3 top-3 rounded-md bg-gray-700 px-3 py-1.5 text-xs font-medium text-gray-200 hover:bg-gray-600"
              >
                {copied ? "✅ Copiado!" : "📋 Copiar Prompt"}
              </button>
            </div>

            {/* Separator */}
            <hr className="border-gray-200" />

            {/* Uploader */}
            <HTMLUploader
              prospectId={prospect.id}
              onSuccess={handleUpdate}
            />
          </div>
        );

      // ================ DEMO_UPLOADED ================
      case "demo_uploaded":
        return (
          <div className="space-y-6">
            <h3 className="text-lg font-semibold text-gray-900">
              Demo desplegada
            </h3>

            {/* Demo link */}
            {prospect.demo_url && (
              <>
                <a
                  href={prospect.demo_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 text-sm font-medium text-blue-600 hover:text-blue-700 hover:underline"
                >
                  🌐 Ver Demo en vivo
                  <svg
                    className="h-4 w-4"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
                    />
                  </svg>
                </a>

                {/* Preview iframe */}
                <div className="overflow-hidden rounded-lg border border-gray-200">
                  <iframe
                    src={prospect.demo_url}
                    className="h-[400px] w-full"
                    title="Demo preview"
                    sandbox="allow-scripts allow-same-origin"
                  />
                </div>
              </>
            )}

            {/* Send email */}
            <div className="space-y-2">
              {!prospect.contact_email && (
                <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
                  ⚠️ No se encontró email de contacto durante el enriquecimiento.
                  Necesitas añadir uno manualmente antes de enviar el email.
                </div>
              )}
              <button
                onClick={handleSendEmail}
                disabled={isLoading || !prospect.contact_email}
                className="inline-flex items-center rounded-lg bg-green-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {isLoading ? (
                  <>
                    <svg
                      className="-ml-1 mr-2 h-4 w-4 animate-spin"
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
                    Redactando y enviando email con IA...
                  </>
                ) : (
                  "📧 Enviar Email de Presentación"
                )}
              </button>
            </div>
          </div>
        );

      // =================== CONTACTED ===================
      case "contacted":
        return (
          <div className="space-y-6 text-center">
            <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-green-100">
              <svg
                className="h-10 w-10 text-green-600"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M5 13l4 4L19 7"
                />
              </svg>
            </div>
            <h3 className="text-xl font-semibold text-gray-900">
              ✅ Proceso completado
            </h3>
            <p className="text-sm text-gray-600">
              Email enviado a{" "}
              <strong>{prospect.contact_email}</strong>
            </p>
            <p className="text-xs text-gray-400">
              Actualizado: {new Date(prospect.updated_at).toLocaleString("es-ES")}
            </p>
            <button
              onClick={() => router.push("/dashboard")}
              className="inline-flex items-center rounded-lg bg-gray-100 px-5 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-200"
            >
              ← Volver al Dashboard
            </button>
          </div>
        );

      // ===================== ERROR =====================
      case "error":
        return (
          <div className="space-y-4">
            <div className="rounded-lg border border-red-200 bg-red-50 p-4">
              <h4 className="font-semibold text-red-800">
                Ha ocurrido un error
              </h4>
              <p className="mt-1 text-sm text-red-700">
                {prospect.status_message || "Error desconocido"}
              </p>
            </div>
            <button
              onClick={handleRetry}
              className="inline-flex items-center rounded-lg bg-red-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-red-700"
            >
              🔄 Reintentar
            </button>
          </div>
        );

      default:
        return null;
    }
  }

  // ---- Main layout ----

  return (
    <div className="space-y-6">
      {/* Back link */}
      <button
        onClick={() => router.push("/dashboard")}
        className="text-sm text-gray-500 hover:text-gray-700"
      >
        ← Volver al Dashboard
      </button>

      {/* Error message (from action failures) */}
      {error && (
        <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* ---- Left column: business info ---- */}
        <div className="rounded-xl bg-white p-6 shadow-md lg:col-span-1">
          <div className="space-y-4">
            <div className="flex items-start justify-between">
              <h2 className="text-xl font-bold text-gray-900">
                {prospect.name}
              </h2>
              <StatusBadge status={prospect.status} />
            </div>

            <dl className="space-y-3 text-sm">
              {prospect.address && (
                <div>
                  <dt className="font-medium text-gray-500">Dirección</dt>
                  <dd className="text-gray-900">{prospect.address}</dd>
                </div>
              )}
              {prospect.phone && (
                <div>
                  <dt className="font-medium text-gray-500">Teléfono</dt>
                  <dd className="text-gray-900">{prospect.phone}</dd>
                </div>
              )}
              {prospect.website && (
                <div>
                  <dt className="font-medium text-gray-500">Web actual</dt>
                  <dd>
                    <a
                      href={prospect.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:underline"
                    >
                      {prospect.website}
                    </a>
                  </dd>
                </div>
              )}
              {prospect.contact_email && (
                <div>
                  <dt className="font-medium text-gray-500">Email</dt>
                  <dd className="text-gray-900">{prospect.contact_email}</dd>
                </div>
              )}
              {prospect.google_rating !== null && (
                <div>
                  <dt className="font-medium text-gray-500">Rating Google</dt>
                  <dd className="text-gray-900">
                    ⭐ {prospect.google_rating} ({prospect.google_reviews_count ?? 0} reseñas)
                  </dd>
                </div>
              )}
              <div>
                <dt className="font-medium text-gray-500">Creado</dt>
                <dd className="text-gray-900">
                  {new Date(prospect.created_at).toLocaleString("es-ES")}
                </dd>
              </div>
            </dl>

            {/* Delete button */}
            <hr className="border-gray-200" />
            <button
              onClick={handleDelete}
              className="text-xs text-red-500 hover:text-red-700 hover:underline"
            >
              Eliminar prospecto
            </button>
          </div>
        </div>

        {/* ---- Right column: action panel ---- */}
        <div className="rounded-xl bg-white p-6 shadow-md lg:col-span-2">
          {renderActionPanel()}
        </div>
      </div>
    </div>
  );
}
