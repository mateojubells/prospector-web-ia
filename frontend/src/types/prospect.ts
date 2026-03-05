/**
 * TypeScript interfaces that mirror the Pydantic models from the backend.
 */

export interface ProspectResponse {
  id: string;
  created_at: string;
  updated_at: string;
  name: string;
  address: string | null;
  phone: string | null;
  website: string | null;
  contact_email: string | null;
  google_rating: number | null;
  google_reviews_count: number | null;
  status:
    | "new"
    | "enriching"
    | "prompt_generated"
    | "demo_uploaded"
    | "contacted"
    | "error";
  status_message: string | null;
  gmaps_data: Record<string, unknown> | null;
  enriched_data: Record<string, unknown> | null;
  generated_prompt: string | null;
  demo_url: string | null;
  photo_urls: string[] | null;
  visual_analysis: Record<string, unknown> | null;
  data_quality_score: number | null;
  sources_used: string[] | null;
}

export interface ProspectingRequest {
  search_term: string;
  location: string;
  max_results?: number;
}

export interface ProspectingResponse {
  message: string;
  new_prospects_found: number;
  skipped_duplicates: number;
}

export interface GeneratePromptResponse {
  prospect: ProspectResponse;
  data_quality_score: number;
  sources_used: string[];
  warning: string | null;
}
