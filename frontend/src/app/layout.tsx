import type { Metadata, Viewport } from "next";
import { Bricolage_Grotesque, Inter } from "next/font/google";
import "./globals.css";
import { Suspense } from "react";
import Cabecalho from "@/components/Cabecalho";

const bricolage = Bricolage_Grotesque({
  subsets: ["latin"],
  weight: ["600", "700"],
  variable: "--fonte-display",
});

const inter = Inter({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--fonte-corpo",
});

/**
 * URL pública canônica do site (sem barra no final).
 * Em produção, defina NEXT_PUBLIC_SITE_URL com o domínio final,
 * sem www (ex.: https://listafeita.com.br — domínio a confirmar).
 * É essa URL que alimenta canonical, Open Graph, robots e sitemap.
 */
const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000").replace(/\/$/, "");

const TITULO = "Lista Feita — lista de compras online para montar, compartilhar e riscar";
const DESCRICAO =
  "Monte sua lista de compras de supermercado por categoria, compartilhe com a família por link e risque item a item durante as compras. Direto do celular, sem instalar nada.";

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: { default: TITULO, template: "%s · Lista Feita" },
  description: DESCRICAO,
  applicationName: "Lista Feita",
  authors: [{ name: "Primeira Classe", url: "https://primeiraclasse.dev.br" }],
  creator: "Primeira Classe",
  publisher: "Primeira Classe",
  category: "utilidades",
  keywords: [
    "lista de compras online",
    "lista de supermercado",
    "compartilhar lista de compras",
    "lista de compras compartilhada",
    "organizar compras do mês",
    "Lista Feita",
  ],
  alternates: { canonical: `${SITE_URL}/` },
  manifest: "/manifest.webmanifest",
  icons: {
    icon: [
      { url: "/favicon.svg", type: "image/svg+xml" },
      { url: "/favicon.ico", sizes: "any" },
      { url: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { url: "/icon-512.png", sizes: "512x512", type: "image/png" },
    ],
    apple: [{ url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
  },
  appleWebApp: { capable: true, title: "Lista Feita", statusBarStyle: "default" },
  formatDetection: { telephone: false },
  robots: {
    index: true,
    follow: true,
    googleBot: { index: true, follow: true, "max-image-preview": "large" },
  },
  openGraph: {
    title: TITULO,
    description: DESCRICAO,
    url: `${SITE_URL}/`,
    siteName: "Lista Feita",
    images: [
      {
        url: "/og.png",
        width: 1200,
        height: 630,
        alt: "Lista Feita — monte, compartilhe, risque",
      },
    ],
    locale: "pt_BR",
    type: "website",
  },
  twitter: {
    card: "summary_large_image",
    title: TITULO,
    description: DESCRICAO,
    images: ["/og.png"],
  },
  // Preencha via .env.local quando criar as propriedades (opcional;
  // a verificação por DNS dispensa estas tags).
  verification: {
    google: process.env.NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION || undefined,
    other: process.env.NEXT_PUBLIC_BING_SITE_VERIFICATION
      ? { "msvalidate.01": process.env.NEXT_PUBLIC_BING_SITE_VERIFICATION }
      : undefined,
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#175C3A" },
    { media: "(prefers-color-scheme: dark)", color: "#101613" },
  ],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR">
      <body className={`${bricolage.variable} ${inter.variable}`}>
        <Suspense fallback={null}>
          <Cabecalho />
        </Suspense>
        <main className="conteiner">{children}</main>
      </body>
    </html>
  );
}
