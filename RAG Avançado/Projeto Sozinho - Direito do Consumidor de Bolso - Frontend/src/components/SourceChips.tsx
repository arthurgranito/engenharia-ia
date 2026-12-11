import { motion } from 'framer-motion';
import type { Fonte } from '../types';

interface SourceChipsProps {
  fontes: Fonte[];
  visible: boolean;
}

const CDC_BASE_URL =
  'https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm';
const DECRETO_SAC_BASE_URL =
  'https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2026/decreto/D13135.htm';

function buildLawUrl(fonte: Fonte): string {
  const leiNormalized = fonte.lei.toLowerCase();
  const isDecretoSac =
    leiNormalized.includes('13.135') ||
    leiNormalized.includes('13135') ||
    leiNormalized.includes('decreto') ||
    leiNormalized.includes('sac');

  const baseUrl = isDecretoSac ? DECRETO_SAC_BASE_URL : CDC_BASE_URL;
  const artigoClean = fonte.artigo
    .replace(/^art\.?\s*/i, '')
    .replace(/[^\w-]/g, '');

  return artigoClean ? `${baseUrl}#art${artigoClean}` : baseUrl;
}

export function SourceChips({ fontes, visible }: SourceChipsProps) {
  if (!fontes || fontes.length === 0 || !visible) {
    return null;
  }

  return (
    <div
      className="mt-3.5 flex flex-wrap gap-2"
      aria-label="Artigos da lei citados"
    >
      {fontes.map((fonte, index) => {
        const href = buildLawUrl(fonte);
        const label = `${fonte.lei} · art. ${fonte.artigo}`;

        return (
          <motion.a
            key={`${fonte.lei}-${fonte.artigo}-${index}`}
            href={href}
            target="_blank"
            rel="noopener noreferrer"
            aria-label={`Abrir ${label} no site do Planalto em nova aba`}
            initial={{ opacity: 0, scale: 0.82, y: 4 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{
              delay: index * 0.08,
              type: 'spring',
              stiffness: 420,
              damping: 22,
            }}
            whileHover={{ y: -1 }}
            className="theme-transition inline-flex items-center gap-1.5 rounded-full border border-[var(--accent-border)] bg-[var(--accent-soft)] px-3 py-1 text-xs font-medium text-[var(--accent)] hover:border-[var(--accent)] hover:bg-[var(--accent-soft)]"
          >
            <span>{label}</span>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
              className="h-3 w-3 opacity-80"
              aria-hidden="true"
            >
              <path d="M15 3h6v6" />
              <path d="M10 14 21 3" />
              <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
            </svg>
          </motion.a>
        );
      })}
    </div>
  );
}
