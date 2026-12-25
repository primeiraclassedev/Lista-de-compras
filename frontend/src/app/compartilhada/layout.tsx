import type { Metadata } from "next";

/**
 * Lista compartilhada por token: pública para quem tem o link,
 * mas nunca indexável — o token é a chave de acesso.
 */
export const metadata: Metadata = {
  title: "Lista compartilhada",
  description: "Lista de compras compartilhada pelo Lista Feita.",
  robots: { index: false, follow: false },
};

export default function CompartilhadaLayout({ children }: { children: React.ReactNode }) {
  return children;
}
