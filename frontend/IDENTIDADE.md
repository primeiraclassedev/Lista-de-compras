# Identidade visual — Lista Feita

## Conceito

A marca é a lista de papel da feira, resolvida no celular: fundo quente de papel,
verde profundo de hortifruti (não o verde neon de delivery) e um amarelo-milho que
só aparece no momento da conquista — o check do item comprado. Praticidade e
economia de tempo, com cara de mercado brasileiro sem caricatura: nada de
ilustração fofa, gradiente ou sombra pesada. O símbolo junta os três gestos do
produto numa forma só: a sacola, a linha da lista e o risco de "já peguei".

Tagline: **monte, compartilhe, risque**.

## Nome do produto

**Lista Feita** — aprovado pelo Willian em 25/12/2026, junto com o visual.
Tagline: monte, compartilhe, risque.

## Paleta

Cinco cores + neutros de apoio. Contrastes medidos (WCAG 2.1), não estimados.

| Cor | Hex | Uso | Contraste |
| --- | --- | --- | --- |
| Verde Feira (primária) | `#175C3A` | Botão primário, logo, links, item comprado, sucesso | branco sobre ela **7,99:1**; ela sobre Papel **7,41:1** |
| Amarelo Milho (acento) | `#F2B33D` | Só preenchimento: check do logo, destaque, progresso, badge | Tinta sobre ele **8,00:1**. Nunca como texto sobre fundo claro (reprova) |
| Papel (fundo) | `#FAF6EE` | Fundo das telas no light | — |
| Branco Quente (superfície) | `#FFFFFF` | Cards, inputs, modais | Tinta sobre ele **14,87:1** |
| Tinta (texto) | `#1E2A24` | Texto principal | sobre Papel **13,80:1** |
| Texto secundário | `#5A6B60` | Legendas, metadados, placeholder | sobre Papel **5,26:1**; sobre Branco **5,67:1** |
| Borda | `#E3DAC6` | Bordas de card/input, divisores | decorativo |
| Verde Suave | `#E3EFE5` | Fundo de chip selecionado / sucesso | Verde Feira sobre ele **6,75:1** |
| Erro | `#B3261E` | Erro de formulário, excluir | branco sobre ele **6,54:1** |

Regras: um único botão preenchido de verde por tela (a ação principal); amarelo
nunca carrega texto pequeno nem é a única forma de indicar estado (o item
comprado também risca o nome e muda o checkbox).

### Dark mode

| Papel | Hex | Contraste |
| --- | --- | --- |
| Fundo | `#101613` | Texto `#EEF3EE` sobre ele **16,31:1** |
| Superfície | `#1A211D` | Texto sobre ela **14,61:1** |
| Texto | `#EEF3EE` | — |
| Texto secundário | `#A7B8AB` | sobre Fundo **8,80:1** |
| Primária (clara) | `#5FD08F` | sobre Fundo **9,51:1**; texto `#0E2417` sobre ela **8,50:1** |
| Acento | `#F2B33D` | sobre Fundo **9,85:1** |
| Borda | `#2A332C` | decorativo |
| Erro | `#F2B8B5` | sobre Superfície **9,61:1** |

No dark, a primária clareia e perde saturação (o verde escuro some no fundo
preto); o amarelo fica igual — é a âncora da marca nos dois temas.

## Tipografia

Google Fonts, gratuitas, com acentuação completa do pt-BR:

- **Títulos e logo: Bricolage Grotesque** 600/700 — grotesca com personalidade,
  lembra letreiro de mercado sem virar fonte "temática".
- **Texto e interface: Inter** 400/500/600 — legível em tamanho pequeno na
  prateleira, com o celular numa mão só.

| Papel | Fonte | Tamanho / linha | Peso |
| --- | --- | --- | --- |
| Display (landing) | Bricolage | 40–56px / 1,1 | 700 |
| Título de tela (h1) | Bricolage | 28px / 1,2 | 700 |
| Título de seção (h2) | Bricolage | 20px / 1,25 | 600 |
| Título de card | Inter | 16px / 1,35 | 600 |
| Corpo | Inter | 16px / 1,55 | 400 |
| Corpo pequeno | Inter | 14px / 1,5 | 400/500 |
| Legenda/metadado | Inter | 13px / 1,45 | 500 |
| Rótulo maiúsculo | Inter | 12px / 1,4, `letter-spacing: 0.05em` | 600 |

Títulos com `letter-spacing: -0.01em` a `-0.02em`. Quantidades e contadores com
`font-variant-numeric: tabular-nums`. Input com 16px no mobile (evita o zoom
automático do iOS).

## Logo

**Símbolo:** sacola verde de cantos arredondados, uma linha branca (a linha da
lista) e o check amarelo por cima (o item riscado). Traço grosso e forma cheia
para continuar legível em 16px de favicon.

- **Área de respiro:** metade da altura do símbolo em todos os lados.
- **Tamanho mínimo:** símbolo 16px; logo horizontal 120px de largura.
- **Versões:** `logo.svg` (principal), `logo-dark.svg` (sobre fundo escuro),
  `logo-mono.svg` e `logo-mono-horizontal.svg` (uma cor, para impressão/carimbo),
  `simbolo.svg` e `simbolo-dark.svg` (só o símbolo), `favicon.svg` / `favicon.ico`,
  `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` (PWA) e `og.png`
  (1200×630, compartilhamento).
- O texto do logo usa Bricolage Grotesque; se o front não carregar a fonte onde
  o SVG for usado como `<img>`, prefira montar logo em HTML (símbolo SVG + texto)
  ou converter o texto em curvas antes de publicar.
- Não distorcer, não trocar as cores, não pôr sobre foto sem véu Papel/Tinta.

## Tokens (CSS variables — colar no front)

```css
:root {
  --color-bg: #FAF6EE;
  --color-surface: #FFFFFF;
  --color-text: #1E2A24;
  --color-text-secondary: #5A6B60;
  --color-border: #E3DAC6;
  --color-accent: #175C3A;          /* primária */
  --color-accent-hover: #124A2E;
  --color-on-accent: #FFFFFF;
  --color-highlight: #F2B33D;       /* amarelo-milho, só preenchimento */
  --color-on-highlight: #1E2A24;
  --color-accent-soft: #E3EFE5;
  --color-error: #B3261E;
  --color-success: #175C3A;
  --radius-sm: 8px; --radius-md: 12px; --radius-lg: 16px;
  --font-display: "Bricolage Grotesque", sans-serif;
  --font-body: "Inter", sans-serif;
}
.dark {
  --color-bg: #101613;
  --color-surface: #1A211D;
  --color-text: #EEF3EE;
  --color-text-secondary: #A7B8AB;
  --color-border: #2A332C;
  --color-accent: #5FD08F;
  --color-accent-hover: #7ADBA3;
  --color-on-accent: #0E2417;
  --color-highlight: #F2B33D;
  --color-on-highlight: #1E2A24;
  --color-accent-soft: #1E3327;
  --color-error: #F2B8B5;
  --color-success: #5FD08F;
}
```

Um mecanismo só de troca de tema (classe `.dark` no `<html>`), sem misturar com
`prefers-color-scheme` nos mesmos tokens.

## Componentes-base

- **Botão primário:** fundo Verde Feira, texto branco, raio 12px, altura mínima
  48px, peso 600. Hover escurece (`--color-accent-hover`), foco com anel de 2px
  Amarelo Milho + offset, desabilitado com 45% de opacidade e sem hover.
- **Botão secundário:** fundo superfície, borda 1px `--color-border`, texto
  Tinta; hover com fundo Verde Suave. Ação destrutiva: texto Erro, sem
  preenchimento (preencher só na confirmação).
- **Input:** fundo superfície, borda 1px, raio 12px, 16px no mobile; foco com
  borda Verde Feira + anel suave; erro com borda Erro e mensagem abaixo (nunca
  só a cor); sucesso com check verde à direita.
- **Card de lista:** superfície, borda 1px, raio 16px, padding 16–20px; título
  16px/600, metadado secundário ("24 itens · 9 comprados"), barra de progresso
  fina (trilho Verde Suave, preenchimento Amarelo Milho) e contagem tabular.
  Sombra só se precisar elevar — borda faz a estrutura.
- **Item da lista:** linha de no mínimo 52px (alvo de toque no mercado),
  checkbox redondo de 26px à esquerda; comprado = checkbox verde com check
  branco, nome riscado e em texto secundário, quantidade mantida visível.
  Quantidade/unidade à direita em secundário tabular ("2 kg", "1 dz").
- **Chip de categoria:** pílula com ícone + nome, borda 1px; selecionado com
  fundo Verde Suave e texto Verde Feira (no dark, `--color-accent-soft` +
  primária clara). Ícone no mesmo peso do texto (traço 2px em 20px).
- **Estados:** hover só em `@media (hover: hover)`; foco sempre visível;
  carregando com skeleton na cor da borda, sem spinner colorido; vazio com
  símbolo em Verde Suave + uma frase e o botão da ação.

## Ícones das 17 categorias (Lucide)

Uma biblioteca só (Lucide, traço 2px, `currentColor`):

| Categoria | Ícone Lucide | Categoria | Ícone Lucide |
| --- | --- | --- | --- |
| Supermercado | `shopping-cart` | Utilidades | `house` |
| Farmácia | `pill` | Ferramentas | `wrench` |
| Higiene Pessoal | `shower-head` | Especiarias e Granel | `wheat` |
| Faxina | `spray-can` | Papelaria | `pencil-ruler` |
| Bebidas | `cup-soda` | Eletrônicos | `plug-zap` |
| Pet Shop | `paw-print` | Panificadora | `croissant` |
| Descartáveis | `layers` | Guloseimas | `candy` |
| Hortifruti | `apple` | Jardinagem | `sprout` |
| Açougue | `beef` | | |

## Arquivos

`logo.svg`, `logo-dark.svg`, `logo-mono.svg`, `logo-mono-horizontal.svg`,
`simbolo.svg`, `simbolo-dark.svg`, `favicon.svg`, `favicon.ico`, `icon-192.png`, `icon-512.png`,
`apple-touch-icon.png`, `og.png`, `preview.html`, `preview.png` e este guia.
