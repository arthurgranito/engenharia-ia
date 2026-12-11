import { useEffect, useRef } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import type { ChatMessage } from '../types';
import { EmptyState } from './EmptyState';
import { MessageBubble } from './MessageBubble';
import { TypingIndicator } from './TypingIndicator';

interface ChatWindowProps {
  messages: ChatMessage[];
  isLoading: boolean;
  onSelectSuggestion: (question: string) => void;
  onRetry: (question: string) => void;
  onAnimationDone: (messageId: string) => void;
}

export function ChatWindow({
  messages,
  isLoading,
  onSelectSuggestion,
  onRetry,
  onAnimationDone,
}: ChatWindowProps) {
  const bottomRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' });
  }, [messages, isLoading]);

  return (
    <main className="mx-auto flex w-full max-w-[760px] flex-1 flex-col px-4 pt-6 pb-36">
      <AnimatePresence mode="wait">
        {messages.length === 0 ? (
          <EmptyState
            key="empty"
            onSelectQuestion={onSelectSuggestion}
            disabled={isLoading}
          />
        ) : (
          <motion.div
            key="messages"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="flex flex-col gap-5"
            aria-label="Histórico da conversa"
          >
            {messages.map((message, index) => (
              <MessageBubble
                key={message.id}
                message={message}
                index={index}
                isLoading={isLoading}
                onRetry={onRetry}
                onAnimationDone={onAnimationDone}
              />
            ))}

            <AnimatePresence>
              {isLoading && <TypingIndicator key="typing-indicator" />}
            </AnimatePresence>

            <div ref={bottomRef} className="h-1" />
          </motion.div>
        )}
      </AnimatePresence>
    </main>
  );
}
