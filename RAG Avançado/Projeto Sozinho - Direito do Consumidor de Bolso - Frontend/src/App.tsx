import { useCallback, useEffect, useState } from 'react';
import { MotionConfig } from 'framer-motion';
import { perguntar } from './api';
import type { ChatMessage, Theme } from './types';
import { ChatWindow } from './components/ChatWindow';
import { Composer } from './components/Composer';
import { ThemeToggle } from './components/ThemeToggle';

const STORAGE_SESSAO_KEY = 'dcb_sessao_id';
const STORAGE_MESSAGES_KEY = 'dcb_messages';
const STORAGE_THEME_KEY = 'dcb_theme';

function loadInitialTheme(): Theme {
  try {
    const saved = localStorage.getItem(STORAGE_THEME_KEY);
    if (saved === 'light' || saved === 'dark') {
      return saved;
    }
  } catch {
    // ignore storage errors
  }
  return 'dark';
}

function loadInitialSessaoId(): string | null {
  try {
    return localStorage.getItem(STORAGE_SESSAO_KEY);
  } catch {
    return null;
  }
}

function loadInitialMessages(): ChatMessage[] {
  try {
    const raw = localStorage.getItem(STORAGE_MESSAGES_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as ChatMessage[];
    if (!Array.isArray(parsed)) return [];
    return parsed.map((msg) => ({ ...msg, shouldAnimate: false }));
  } catch {
    return [];
  }
}

function createId(): string {
  if (typeof crypto !== 'undefined' && 'randomUUID' in crypto) {
    return crypto.randomUUID();
  }
  return `${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

export default function App() {
  const [theme, setTheme] = useState<Theme>(loadInitialTheme);
  const [sessaoId, setSessaoId] = useState<string | null>(loadInitialSessaoId);
  const [messages, setMessages] = useState<ChatMessage[]>(loadInitialMessages);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    try {
      localStorage.setItem(STORAGE_THEME_KEY, theme);
    } catch {
      // ignore
    }
  }, [theme]);

  useEffect(() => {
    try {
      const toPersist = messages.map(({ shouldAnimate: _, ...rest }) => rest);
      localStorage.setItem(STORAGE_MESSAGES_KEY, JSON.stringify(toPersist));
    } catch {
      // ignore
    }
  }, [messages]);

  useEffect(() => {
    try {
      if (sessaoId) {
        localStorage.setItem(STORAGE_SESSAO_KEY, sessaoId);
      } else {
        localStorage.removeItem(STORAGE_SESSAO_KEY);
      }
    } catch {
      // ignore
    }
  }, [sessaoId]);

  const sendQuestion = useCallback(
    async (question: string, isRetry = false) => {
      const trimmed = question.trim();
      if (!trimmed || isLoading) return;

      if (!isRetry) {
        const userMessage: ChatMessage = {
          id: createId(),
          role: 'user',
          content: trimmed,
          createdAt: Date.now(),
        };
        setMessages((prev) => [...prev, userMessage]);
      } else {
        setMessages((prev) => {
          const last = prev[prev.length - 1];
          if (last && last.role === 'error') {
            return prev.slice(0, -1);
          }
          return prev;
        });
      }

      setIsLoading(true);

      try {
        const data = await perguntar(trimmed, sessaoId);
        if (data.sessao_id) {
          setSessaoId(data.sessao_id);
        }

        const assistantMessage: ChatMessage = {
          id: createId(),
          role: 'assistant',
          content: data.resposta,
          perguntaUsada: data.pergunta_usada,
          fontes: data.fontes,
          shouldAnimate: true,
          createdAt: Date.now(),
        };

        setMessages((prev) => [...prev, assistantMessage]);
      } catch (err) {
        const friendlyMessage =
          err instanceof Error
            ? err.message
            : 'Não foi possível obter uma resposta agora. Tente novamente.';

        const errorMessage: ChatMessage = {
          id: createId(),
          role: 'error',
          content: friendlyMessage,
          failedQuestion: trimmed,
          createdAt: Date.now(),
        };

        setMessages((prev) => [...prev, errorMessage]);
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading, sessaoId]
  );

  const handleNewConversation = () => {
    if (isLoading) return;
    setSessaoId(null);
    setMessages([]);
    try {
      localStorage.removeItem(STORAGE_SESSAO_KEY);
      localStorage.removeItem(STORAGE_MESSAGES_KEY);
    } catch {
      // ignore
    }
  };

  const handleAnimationDone = useCallback((messageId: string) => {
    setMessages((prev) =>
      prev.map((msg) =>
        msg.id === messageId ? { ...msg, shouldAnimate: false } : msg
      )
    );
  }, []);

  const handleToggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  return (
    <MotionConfig reducedMotion="user">
      <div className="theme-transition flex min-h-full flex-col bg-[var(--bg)] text-[var(--text)]">
        <header className="theme-transition sticky top-0 z-10 border-b border-[var(--border)] bg-[var(--bg)]/85 backdrop-blur-md">
          <div className="mx-auto flex h-14 w-full max-w-[760px] items-center justify-between px-4">
            <div className="flex items-center gap-2.5">
              <div
                className="flex h-8 w-8 items-center justify-center rounded-lg border border-[var(--accent-border)] bg-[var(--accent-soft)] text-[var(--accent)]"
                aria-hidden="true"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.9"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="h-4 w-4"
                >
                  <path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
                  <path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
                  <path d="M7 21h10" />
                  <path d="M12 3v18" />
                  <path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2" />
                </svg>
              </div>
              <span className="font-display text-base font-semibold tracking-tight text-[var(--text)] sm:text-lg">
                Direito do Consumidor de Bolso
              </span>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={handleNewConversation}
                disabled={isLoading || (messages.length === 0 && !sessaoId)}
                aria-label="Iniciar nova conversa"
                className="theme-transition inline-flex h-9 items-center gap-1.5 rounded-lg border border-[var(--border)] bg-[var(--surface)] px-3 text-xs font-medium text-[var(--text)] hover:border-[var(--accent-border)] hover:text-[var(--accent)] disabled:cursor-not-allowed disabled:opacity-45 cursor-pointer"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  className="h-3.5 w-3.5"
                  aria-hidden="true"
                >
                  <path d="M12 5v14" />
                  <path d="M5 12h14" />
                </svg>
                <span>Nova conversa</span>
              </button>

              <ThemeToggle theme={theme} onToggle={handleToggleTheme} />
            </div>
          </div>
        </header>

        <ChatWindow
          messages={messages}
          isLoading={isLoading}
          onSelectSuggestion={(q) => void sendQuestion(q)}
          onRetry={(q) => void sendQuestion(q, true)}
          onAnimationDone={handleAnimationDone}
        />

        <Composer onSend={(q) => void sendQuestion(q)} disabled={isLoading} />
      </div>
    </MotionConfig>
  );
}
