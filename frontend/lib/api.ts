/**
 * API client utilities for backend communication.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface ProcessUrlResponse {
  url: string;
  chunks_created: number;
  chunk_ids: string[];
  index_name: string;
  message: string;
}

export interface SearchResult {
  chunk_id: string;
  content: string;
  token_count: number;
  relevance_score: number;
  metadata?: {
    source_url?: string;
    chunk_index?: number;
  };
}

export interface SearchResponse {
  query: string;
  results: SearchResult[];
  total_chunks: number;
}

export interface SearchRequest {
  query: string;
  index_name?: string;
  min_score?: number;
  top_k?: number;
}

/**
 * Process a URL and index its content.
 */
export async function processUrl(url: string): Promise<ProcessUrlResponse> {
  const response = await fetch(`${API_BASE_URL}/process-url`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ url: url.trim() }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Failed to process URL: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Search for query across indexed content.
 */
export async function searchContent(
  query: string,
  options?: {
    index_name?: string;
    min_score?: number;
    top_k?: number;
  }
): Promise<SearchResponse> {
  const response = await fetch(`${API_BASE_URL}/search`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      query: query.trim(),
      index_name: options?.index_name || "html-chunks",
      min_score: options?.min_score,
      top_k: options?.top_k,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || `Search failed: ${response.statusText}`);
  }

  return response.json();
}

/**
 * Get health status of the API.
 */
export async function getHealth(): Promise<{
  status: string;
  pinecone_configured: boolean;
  pinecone_status: string;
  version: string;
}> {
  const response = await fetch(`${API_BASE_URL}/health`);
  return response.json();
}

