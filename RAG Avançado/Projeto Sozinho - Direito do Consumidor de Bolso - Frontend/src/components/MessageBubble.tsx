import { useEffect, useState } from 'react';
import { motion, AnimatePresence, useReducedMotion } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import type { ChatMessage } from '../types';
import { SourceChips } from './SourceChips';

interface MessageBubbleProps {
  message: ChatMessage;
  index: number;
  isLoading: boolean;
  onRetry?: (question: string) => void;
  onAnimationDone?: (messageId: string) => void;
}

export function MessageBubble({
  message,
  index,
  isLoading,
  onRetry,
  onAnimationDone,
}: MessageBubbleProps) {
  const prefersReducedMotion = useReducedMotion();
  const shouldTypewrite =
    message.role === 'assistant' &&
    Boolean(message.shouldAnimate) &&
    !prefersReducedMotion;

  const [visibleLength, setVisibleLength] = useState<number>(
    shouldTypewrite ? 0 : message.content.length
  );
  const [isTypingDone, setIsTypingDone] = useState<boolean>(!shouldTypewrite);
  const [isQueryOpen, setIsQueryOpen] = useState<boolean>(false);

  useEffect(() => {
    if (!shouldTypewrite) {
      setVisibleLength(message.content.length);
      setIsTypingDone(true);
      return;
    }

    const totalLength = message.content.length;
    if (totalLength === 0) {
      setIsTypingDone(true);
      onAnimationDone?.(message.id);
      return;
    }

    const totalDurationMs = Math.min(1400, Math.max(400, totalLength * 5));
    let startTime: number | null = null;
    let frameId = 0;

    const step = (timestamp: number) => {
      if (startTime === null) {
        startTime = timestamp;
      }
      const elapsed = timestamp - startTime;
      const progress = Math.min(1, elapsed / totalDurationMs);
      const nextLength = Math.ceil(progress * totalLength);
      setVisibleLength(nextLength);

      if (progress < 1) {
        frameId = window.requestAnimationFrame(step);
      } else {
        setIsTypingDone(true);
        onAnimationDone?.(message.id);
      }
    };

    frameId = window.requestAnimationFrame(step);

    return () => {
      window.cancelAnimationFrame(frameId);
    };
  }, [shouldTypewrite, message.content, message.id, onAnimationDone]);

  const staggerDelay = Math.min(index * 0.03, 0.15);

  if (message.role === 'user') {
    return (
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.22, delay: staggerDelay }}
        className="flex justify-end"
      >
        <div className="theme-transition max-w-[85%] rounded-2xl rounded-br-sm border border-[var(--border)] bg-[var(--surface-user)] px-4 py-3 text-[0.95rem] leading-relaxed text-[var(--text)] whitespace-pre-wrap sm:max-w-[78%]">
          {message.content}
        </div>
      </motion.div>
    );
  }

  if (message.role === 'error') {
    return (
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.22 }}
        role="alert"
        className="flex items-start gap-3"
      >
        <div
          className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-red-500/30 bg-red-500/10 text-red-400"
          aria-hidden="true"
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
          >
            <circle cx="12" cy="12" r="10" />
            <line x1="12" x2="12" y1="8" y2="12" />
            <line x1="12" x2="12.01" y1="16" y2="16" />
          </svg>
        </div>

        <div className="theme-transition flex-1 rounded-2xl rounded-tl-sm border border-red-500/30 bg-[var(--surface)] px-4 py-3.5">
          <p className="text-sm leading-relaxed text-[var(--text)]">
            {message.content}
          </p>
          {message.failedQuestion && onRetry && (
            <button
              type="button"
              disabled={isLoading}
              onClick={() => onRetry(message.failedQuestion!)}
              className="theme-transition mt-3 inline-flex items-center gap-1.5 rounded-lg border border-[var(--border-strong)] bg-[var(--surface-subtle)] px-3 py-1.5 text-xs font-medium text-[var(--text)] hover:border-[var(--accent)] hover:text-[var(--accent)] disabled:cursor-not-allowed disabled:opacity-50 cursor-pointer"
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
                <path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8" />
                <path d="M3 3v5h5" />
              </svg>
              <span>Tentar de novo</span>
            </button>
          )}
        </div>
      </motion.div>
    );
  }

  const displayedContent = isTypingDone
    ? message.content
    : message.content.slice(0, visibleLength);

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.24, delay: staggerDelay }}
      className="flex items-start gap-3"
    >
      <div
        className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-[var(--accent-border)] bg-[var(--accent-soft)] text-[var(--accent)]"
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
          className="h-3.5 w-3.5"
        >
          <path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
          <path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" />
          <path d="M7 21h10" />
          <path d="M12 3v18" />
          <path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2" />
        </svg>
      </div>

      <div className="theme-transition min-w-0 flex-1 rounded-2xl rounded-tl-sm border border-[var(--border)] bg-[var(--surface)] px-4 py-3.5 sm:px-5 sm:py-4">
        <div className="markdown-body">
          <ReactMarkdown>{displayedContent}</ReactMarkdown>
        </div>

        <SourceChips fontes={message.fontes ?? []} visible={isTypingDone} />

        {isTypingDone && message.perguntaUsada && (
          <div className="mt-3 border-t border-[var(--border)] pt-2.5">
            <button
              type="button"
              onClick={() => setIsQueryOpen((prev) => !prev)}
              aria-expanded={isQueryOpen}
              className="inline-flex items-center gap-1.5 text-xs text-[var(--text-muted)] hover:text-[var(--text)] cursor-pointer"
            >
              <span aria-hidden="true">🔎</span>
              <span>Busquei por</span>
              <svg
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                className={`h-3.5 w-3.5 transition-transform duration-200 ${
                  isQueryOpen ? 'rotate-180' : ''
                }`}
                aria-hidden="true"
              >
                <path d="m6 9 6 6 6-6" />
              </svg>
            </button>

            <AnimatePresence initial={false}>
              {isQueryOpen && (
                <motion.p
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: 'auto' }}
                  exit={{ opacity: 0, height: 0 }}
                  transition={{ duration: 0.18 }}
                  className="overflow-hidden pt-1.5 text-xs leading-relaxed text-[var(--text-muted)]"
                >
                  🔎 Busquei por: {message.perguntaUsada}
                </motion.p>
              )}
            </AnimatePresence>
          </div>
        )}
      </div>
    </motion.div>
  );
}
