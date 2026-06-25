import axios from "axios";

// Read VITE_API_URL from environment or fallback to localhost:8000
const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export interface Endpoint {
  id: number;
  path: string;
  method: string;
  description?: string;
  request_schema?: any;
  response_schema?: any;
}

export interface SDKRecommendation {
  id: number;
  sdk_name: string;
  sdk_language: string;
  installation_command: string;
}

export interface AnalyzeRequest {
  doc_url: string;
  use_case: string;
}

export interface AnalyzeResponse {
  api_id: number;
  title: string;
  authentication: string;
  endpoints: Endpoint[];
  recommended_endpoints: Endpoint[];
  sdk_recommendations: SDKRecommendation[];
  strategy_recommendation: string;
}

export interface GenerateWrapperRequest {
  language: string;
  endpoint_ids: number[];
}

export interface WrapperResponse {
  generated_code: string;
}

export interface WrapperDetailResponse {
  id: number;
  api_id: number;
  language: string;
  generated_code: string;
  created_at: string;
}

export interface HistoryItem {
  id: number;
  url: string;
  title: string;
  created_at: string;
  endpoints_count: number;
}

export const apiService = {
  analyze: async (data: AnalyzeRequest): Promise<AnalyzeResponse> => {
    const response = await apiClient.post<AnalyzeResponse>("/analyze", data);
    return response.data;
  },
  
  generateWrapper: async (data: GenerateWrapperRequest): Promise<WrapperResponse> => {
    const response = await apiClient.post<WrapperResponse>("/generate-wrapper", data);
    return response.data;
  },
  
  getHistory: async (): Promise<HistoryItem[]> => {
    const response = await apiClient.get<HistoryItem[]>("/history");
    return response.data;
  },
  
  getWrapperDetail: async (id: number): Promise<WrapperDetailResponse> => {
    const response = await apiClient.get<WrapperDetailResponse>(`/wrapper/${id}`);
    return response.data;
  },
};
