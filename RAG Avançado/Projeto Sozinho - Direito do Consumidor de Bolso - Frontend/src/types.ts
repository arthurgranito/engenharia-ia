export interface Fonte {
  lei: string;
  artigo: string;
}

export type MessageRole = 'user' | 'assistant' | 'error';

export interface ChatMessage {
  id: string;
  role: MessageRole;
  content: string;
  perguntaUsada?: string;
  fontes?: Fonte[];
  failedQuestion?: string;
  shouldAnimate?: boolean;
  createdAt: number;
}

export type Theme = 'dark' | 'light';
