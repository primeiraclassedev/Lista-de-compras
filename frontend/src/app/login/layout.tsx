import type { Metadata } from "next";

/** Login não é página de busca: noindex, mas links seguem valendo. */
export const metadata: Metadata = {
  title: "Entrar",
  description: "Entre no Lista Feita para ver e montar suas listas de compras.",
  robots: { index: false, follow: true },
};

export default function LoginLayout({ children }: { children: React.ReactNode }) {
  return children;
}
