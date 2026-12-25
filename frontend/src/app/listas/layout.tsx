import type { Metadata } from "next";

/** Área do app (minhas listas, nova, detalhe): privada, fora do índice. */
export const metadata: Metadata = {
  title: "Minhas listas",
  robots: { index: false, follow: false },
};

export default function ListasLayout({ children }: { children: React.ReactNode }) {
  return children;
}
