import type { MetadataRoute } from "next";

/**
 * sitemap.xml do Lista Feita — só URLs públicas e indexáveis.
 *
 * Hoje é só a landing (/). Login, cadastro, área do app e listas
 * compartilhadas ficam fora (noindex/privadas). Quando surgirem
 * páginas públicas novas (ex.: /privacidade, /termos, blog),
 * adicione-as aqui — e só aqui se forem indexáveis de verdade.
 */
export default function sitemap(): MetadataRoute.Sitemap {
  const siteUrl = (process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000").replace(/\/$/, "");
  return [
    {
      url: `${siteUrl}/`,
      lastModified: new Date(),
      changeFrequency: "weekly",
      priority: 1,
    },
  ];
}
