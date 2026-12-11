import { motion } from 'framer-motion';

interface EmptyStateProps {
  onSelectQuestion: (question: string) => void;
  disabled: boolean;
}

const SUGGESTED_QUESTIONS = [
  'Posso devolver um produto comprado pela internet?',
  'A loja pode cobrar uma dívida me expondo ao ridículo?',
  'Quanto tempo de garantia tem um produto?',
  'O SAC pode me deixar esperando na linha?',
];

export function EmptyState({ onSelectQuestion, disabled }: EmptyStateProps) {
  return (
    <motion.div
      key="empty-state"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -8 }}
      transition={{ duration: 0.28 }}
      className="flex flex-1 flex-col items-center justify-center py-8 sm:py-14"
    >
      <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-[var(--accent-border)] bg-[var(--accent-soft)] px-3 py-1 text-xs font-medium text-[var(--accent)]">
        <span className="h-1.5 w-1.5 rounded-full bg-[var(--accent)]" aria-hidden="true" />
        <span>CDC · Decreto do SAC</span>
      </div>

      <h1 className="font-display text-center text-3xl font-semibold tracking-tight text-[var(--text)] sm:text-4xl">
        Direito do Consumidor de Bolso
      </h1>

      <p className="mt-3 max-w-lg text-center text-sm leading-relaxed text-[var(--text-muted)] sm:text-base">
        Tire dúvidas sobre o CDC e o Decreto do SAC, com o artigo da lei em cada
        resposta.
      </p>

      <div className="mt-8 grid w-full grid-cols-1 gap-3 sm:mt-10 sm:grid-cols-2">
        {SUGGESTED_QUESTIONS.map((question, index) => (
          <motion.button
            key={question}
            type="button"
            disabled={disabled}
            onClick={() => onSelectQuestion(question)}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.24, delay: 0.06 + index * 0.05 }}
            whileHover={{ y: -3 }}
            whileTap={{ scale: 0.99 }}
            className="theme-transition group flex items-start justify-between gap-3 rounded-xl border border-[var(--border)] bg-[var(--surface)] p-4 text-left text-sm leading-snug text-[var(--text)] hover:border-[#34d399] hover:shadow-sm disabled:cursor-not-allowed disabled:opacity-60 cursor-pointer"
          >
            <span>{question}</span>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="mt-0.5 h-4 w-4 shrink-0 text-[var(--text-muted)] transition-transform duration-200 group-hover:translate-x-0.5 group-hover:text-[var(--accent)]"
              aria-hidden="true"
            >
              <path d="M5 12h14" />
              <path d="m12 5 7 7-7 7" />
            </svg>
          </motion.button>
        ))}
      </div>
    </motion.div>
  );
}
