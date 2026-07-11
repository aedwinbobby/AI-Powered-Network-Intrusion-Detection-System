import { motion } from 'framer-motion';
import type { ReactNode } from 'react';

interface Props { children: ReactNode; title?: string; className?: string; }

export default function GlowCard({ children, title, className = '' }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
      className={`glass-card p-5 ${className}`}
    >
      {title && <h3 className="text-sm font-semibold text-dark-200 mb-4">{title}</h3>}
      {children}
    </motion.div>
  );
}
