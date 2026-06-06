export interface EvidenceItem {
  text: string;
  link?: string;
}

export interface AssistantMessage {
  id: string;
  user_id: string;
  role: "user" | "assistant" | "system" | string;
  message: string;
  created_at: string;
  evidence?: EvidenceItem[];
}

export interface AssistantChatRequest {
  message: string;
}

export interface AssistantChatResponse {
  id: string;
  role: "assistant" | string;
  message: string;
  created_at: string;
  evidence?: EvidenceItem[];
}

export interface AssistantHistoryResponse {
  messages: AssistantMessage[];
}

