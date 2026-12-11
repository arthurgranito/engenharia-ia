import type { Fonte } from './types';

const DEFAULT_API_URL = 'http://127.0.0.1:8000';

export const API_URL = (
  (import.meta.env.VITE_API_URL as string | undefined)?.trim() || DEFAULT_API_URL
).replace(/\/+$/, '');

export interface PerguntarRequest {
  pergunta: string;
  sessao_id: string | null;
}

export interface PerguntarResponse {
  sessao_id: string;
  resposta: string;
  pergunta_usada: string;
  fontes: Fonte[];
}

export async function perguntar(
  pergunta: string,
  sessaoId: string | null,
  signal?: AbortSignal
): Promise<PerguntarResponse> {
  const payload: PerguntarRequest = {
    pergunta,
    sessao_id: sessaoId,
  };

  let response: Response;
  try {
    response = await fetch(`${API_URL}/perguntar`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(payload),
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw err;
    }
    throw new Error(
      'Não foi possível conectar ao servidor. Verifique se o backend está rodando e tente novamente.'
    );
  }

  if (!response.ok) {
    throw new Error(
      `O servidor retornou um erro (${response.status}). Tente novamente em alguns instantes.`
    );
  }

  const data = (await response.json()) as PerguntarResponse;
  return {
    sessao_id: data.sessao_id,
    resposta: data.resposta ?? '',
    pergunta_usada: data.pergunta_usada ?? '',
    fontes: Array.isArray(data.fontes) ? data.fontes : [],
  };
}
