import { apiClient } from "@/services/api-client";
import type {
  AssistantChatRequest,
  AssistantChatResponse,
  AssistantHistoryResponse,
} from "@/types/assistant";

export function sendAssistantMessage(token: string, payload: AssistantChatRequest) {
  return apiClient<AssistantChatResponse>("/api/v1/assistant/chat", {
    method: "POST",
    token,
    body: JSON.stringify(payload),
  });
}

export function fetchAssistantHistory(token: string, limit = 50) {
  return apiClient<AssistantHistoryResponse>(`/api/v1/assistant/history?limit=${limit}`, {
    method: "GET",
    token,
  });
}

