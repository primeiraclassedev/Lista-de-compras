import type { MetadataRoute } from "next";

/**
 * robots.txt do Lista Feita.
 *
 * Estratégia (ver SEO-DEPLOY.md):
 * - A landing (/) é a única página pública indexável.
 * - /login e /cadastro NÃO são bloqueadas aqui de propósito: elas
 *   carregam meta robots noindex, e o buscador precisa poder lê-la.
 *   Bloquear no robots.txt impediria a leitura do noindex e a URL
 *   poderia aparecer no índice sem título/descrição.
 * - Área do app (/listas, /perfil) e links compartilhados
 *   (/compartilhada/[token]) são bloqueadas: são privadas, e o token
 *   da lista compartilhada nunca deve ser rastreado.
 */
export default function robots(): MetadataRoute.Robots {
  const siteUrl = (process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000").replace(/\/$/, "");
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      disallow: ["/listas", "/listas/", "/perfil", "/compartilhada", "/compartilhada/"],
    },
    sitemap: `${siteUrl}/sitemap.xml`,
    host: siteUrl,
  };
}
