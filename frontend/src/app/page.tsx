import type { Metadata } from "next";
import Link from "next/link";
import {
  Apple,
  Beef,
  Candy,
  Check,
  Croissant,
  CupSoda,
  House,
  Layers,
  ListChecks,
  PawPrint,
  PencilRuler,
  Pill,
  PlugZap,
  Share2,
  ShoppingCart,
  ShowerHead,
  SprayCan,
  Sprout,
  Wheat,
  Wrench,
} from "lucide-react";

/**
 * Landing pública do Lista Feita — a página indexável do produto.
 * O app (minhas listas) mora em /listas, atrás de login e fora do índice.
 */

const SITE_URL = (process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000").replace(/\/$/, "");

export const metadata: Metadata = {
  title: "Lista Feita — lista de compras online para montar, compartilhar e riscar",
  description:
    "Monte sua lista de compras de supermercado por categoria, compartilhe com a família por link e risque item a item durante as compras. Direto do celular, sem instalar nada.",
  alternates: { canonical: `${SITE_URL}/` },
};

const CATEGORIAS = [
  { nome: "Supermercado", Icone: ShoppingCart },
  { nome: "Hortifruti", Icone: Apple },
  { nome: "Açougue", Icone: Beef },
  { nome: "Panificadora", Icone: Croissant },
  { nome: "Bebidas", Icone: CupSoda },
  { nome: "Faxina", Icone: SprayCan },
  { nome: "Higiene Pessoal", Icone: ShowerHead },
  { nome: "Farmácia", Icone: Pill },
  { nome: "Guloseimas", Icone: Candy },
  { nome: "Pet Shop", Icone: PawPrint },
  { nome: "Descartáveis", Icone: Layers },
  { nome: "Utilidades", Icone: House },
  { nome: "Especiarias e Granel", Icone: Wheat },
  { nome: "Papelaria", Icone: PencilRuler },
  { nome: "Eletrônicos", Icone: PlugZap },
  { nome: "Ferramentas", Icone: Wrench },
  { nome: "Jardinagem", Icone: Sprout },
];

const PERGUNTAS = [
  {
    pergunta: "Como começo a usar o Lista Feita?",
    resposta:
      "Crie sua conta com e-mail ou com o Google, escolha as categorias da compra e monte a primeira lista em minutos, direto do navegador.",
  },
  {
    pergunta: "Preciso instalar algum aplicativo?",
    resposta:
      "Não. O Lista Feita funciona direto no navegador do celular ou do computador. Se quiser, dá para adicionar à tela inicial e usar como aplicativo.",
  },
  {
    pergunta: "Como compartilho minha lista de compras?",
    resposta:
      "Cada lista tem um link próprio de compartilhamento. Quem recebe abre a lista e vê os itens e o que já foi comprado, sem precisar criar conta.",
  },
  {
    pergunta: "Posso reaproveitar a lista do mês passado?",
    resposta:
      "Pode. Duplique uma lista pronta, ajuste quantidades e itens, e a nova lista nasce com tudo desmarcado, pronta para a próxima ida ao supermercado.",
  },
];

const jsonLd = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebSite",
      "@id": `${SITE_URL}/#site`,
      url: `${SITE_URL}/`,
      name: "Lista Feita",
      inLanguage: "pt-BR",
      publisher: { "@id": "https://primeiraclasse.dev.br/#organizacao" },
    },
    {
      "@type": "WebApplication",
      "@id": `${SITE_URL}/#app`,
      name: "Lista Feita",
      url: `${SITE_URL}/`,
      description:
        "Lista de compras online: monte por categoria, compartilhe por link e risque item a item durante as compras no supermercado.",
      applicationCategory: "UtilitiesApplication",
      operatingSystem: "Web",
      inLanguage: "pt-BR",
      author: { "@id": "https://primeiraclasse.dev.br/#organizacao" },
      creator: { "@id": "https://primeiraclasse.dev.br/#organizacao" },
    },
    {
      "@type": "Organization",
      "@id": "https://primeiraclasse.dev.br/#organizacao",
      name: "Primeira Classe",
      url: "https://primeiraclasse.dev.br",
      description: "Desenvolvimento de sistemas e landing pages em Teresina (PI), atendimento 100% online.",
    },
    {
      "@type": "FAQPage",
      mainEntity: PERGUNTAS.map((p) => ({
        "@type": "Question",
        name: p.pergunta,
        acceptedAnswer: { "@type": "Answer", text: p.resposta },
      })),
    },
  ],
};

export default function LandingPage() {
  return (
    <div className="landing">
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
      />

      <section className="landing-hero">
        <p className="landing-selo">Lista de compras online</p>
        <h1>
          Monte, compartilhe, <span className="landing-risco">risque</span>.
        </h1>
        <p className="landing-sub">
          A lista de compras de supermercado sem papel e sem esquecimento: escolha os
          produtos por categoria, defina quantidades, compartilhe com a família por
          link e vá riscando item a item no mercado.
        </p>
        <div className="landing-ctas">
          <Link href="/cadastro" className="btn btn-primario">
            Criar minha lista
          </Link>
          <Link href="/login" className="btn btn-secundario">
            Já tenho conta
          </Link>
        </div>
        <p className="secundario">Sem instalar nada — funciona no navegador do celular.</p>
      </section>

      <section aria-labelledby="como-funciona">
        <h2 id="como-funciona">Como funciona</h2>
        <ol className="landing-passos">
          <li className="card">
            <ListChecks size={28} aria-hidden />
            <h3>1. Monte por categoria</h3>
            <p>
              Escolha as categorias da sua compra e os produtos de cada uma, com
              quantidade e unidade de medida. O catálogo já vem pronto.
            </p>
          </li>
          <li className="card">
            <Share2 size={28} aria-hidden />
            <h3>2. Compartilhe por link</h3>
            <p>
              Mande o link da lista para quem vai ao mercado ou para a família
              conferir. Quem recebe vê tudo sem precisar de conta.
            </p>
          </li>
          <li className="card">
            <Check size={28} aria-hidden />
            <h3>3. Risque no mercado</h3>
            <p>
              Durante as compras, marque cada item comprado e acompanhe o progresso
              da lista até o último risco.
            </p>
          </li>
        </ol>
      </section>

      <section aria-labelledby="categorias">
        <h2 id="categorias">Do hortifruti à faxina, tudo na mesma lista</h2>
        <p className="secundario">
          Catálogo organizado em 17 categorias, do supermercado do mês à compra
          rápida da semana.
        </p>
        <ul className="chips landing-categorias">
          {CATEGORIAS.map(({ nome, Icone }) => (
            <li key={nome} className="chip">
              <Icone size={18} aria-hidden /> {nome}
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="perguntas">
        <h2 id="perguntas">Perguntas frequentes</h2>
        <div className="landing-faq">
          {PERGUNTAS.map((p) => (
            <details key={p.pergunta} className="card">
              <summary>{p.pergunta}</summary>
              <p>{p.resposta}</p>
            </details>
          ))}
        </div>
      </section>

      <section className="landing-final card">
        <h2>Sua próxima lista, feita em minutos</h2>
        <p>Crie a conta, monte a primeira lista e compartilhe com quem compra com você.</p>
        <Link href="/cadastro" className="btn btn-primario">
          Começar agora
        </Link>
      </section>

      <footer className="landing-rodape">
        <p>
          Lista Feita — monte, compartilhe, risque.
          <br />
          Desenvolvido pela{" "}
          <a href="https://primeiraclasse.dev.br/?utm_source=lista-feita&utm_medium=rodape&utm_campaign=credito">
            Primeira Classe
          </a>
          , desenvolvimento de sistemas em Teresina (PI).
        </p>
      </footer>
    </div>
  );
}
