import type { Metadata } from "next";

/** Cadastro não é página de busca: noindex, mas links seguem valendo. */
export const metadata: Metadata = {
  title: "Criar conta",
  description: "Crie sua conta no Lista Feita e monte sua primeira lista de compras.",
  robots: { index: false, follow: true },
};

export default function CadastroLayout({ children }: { children: React.ReactNode }) {
  return children;
}
