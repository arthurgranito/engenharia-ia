import { useEffect, useRef, useState } from 'react';
import type { FormEvent, KeyboardEvent } from 'react';

interface ComposerProps {
  onSend: (question: string) => void;
  disabled: boolean;
}

export function Composer({ onSend, disabled }: ComposerProps) {
  const [value, setValue] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [value]);

  const submit = () => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setValue('');
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    submit();
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      submit();
    }
  };

  const canSend = value.trim().length > 0 && !disabled;

  return (
    <div className="theme-transition fixed inset-x-0 bottom-0 z-20 bg-gradient-to-t from-[var(--bg)] via-[var(--bg)] to-transparent pt-4 pb-3">
      <div className="mx-auto w-full max-w-[760px] px-4">
        <form
          onSubmit={handleSubmit}
          style={{ boxShadow: 'var(--shadow-composer)' }}
          className="theme-transition flex items-end gap-2 rounded-2xl border border-[var(--border-strong)] bg-[var(--surface)] p-2 pl-4 focus-within:border-[var(--accent)]"
        >
          <textarea
            ref={textareaRef}
            rows={1}
            value={value}
            disabled={disabled}
            onChange={(e) => setValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              disabled
                ? 'Aguardando resposta...'
                : 'Pergunte sobre seus direitos de consumidor...'
            }
            aria-label="Digite sua dúvida sobre o Código de Defesa do Consumidor"
            className="max-h-40 min-h-[28px] flex-1 resize-none bg-transparent py-1.5 text-[0.95rem] leading-relaxed text-[var(--text)] placeholder:text-[var(--text-muted)] focus:outline-none disabled:cursor-not-allowed disabled:opacity-60"
          />

          <button
            type="submit"
            disabled={!canSend}
            aria-label="Enviar pergunta"
            title="Enviar (Enter)"
            className="theme-transition inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[var(--accent)] text-[#082016] hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-35 cursor-pointer"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="h-4 w-4"
              aria-hidden="true"
            >
              <path d="M12 19V5" />
              <path d="m5 12 7-7 7 7" />
            </svg>
          </button>
        </form>

        <p className="mt-2.5 text-center text-[11px] leading-snug text-[var(--text-muted)]">
          Orientação geral baseada na lei. Não substitui um advogado ou o Procon.
        </p>
      </div>
    </div>
  );
}
