import type { Metadata } from "next";

/** Perfil é privado: fora do índice. */
export const metadata: Metadata = {
  title: "Meu perfil",
  robots: { index: false, follow: false },
};

export default function PerfilLayout({ children }: { children: React.ReactNode }) {
  return children;
}
