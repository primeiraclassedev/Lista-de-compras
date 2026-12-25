import {
  Apple,
  Beef,
  Candy,
  Croissant,
  CupSoda,
  House,
  Layers,
  PawPrint,
  PencilRuler,
  Pill,
  PlugZap,
  ShoppingCart,
  ShowerHead,
  SprayCan,
  Sprout,
  Wheat,
  Wrench,
  type LucideIcon,
} from "lucide-react";

/** Ícone Lucide de cada categoria do catálogo (ver IDENTIDADE.md). */
const ICONES: Record<string, LucideIcon> = {
  Supermercado: ShoppingCart,
  Farmácia: Pill,
  "Higiene Pessoal": ShowerHead,
  Faxina: SprayCan,
  Bebidas: CupSoda,
  "Pet Shop": PawPrint,
  Descartáveis: Layers,
  Hortifruti: Apple,
  Utilidades: House,
  Ferramentas: Wrench,
  "Especiarias e Granel": Wheat,
  Papelaria: PencilRuler,
  Eletrônicos: PlugZap,
  Panificadora: Croissant,
  Guloseimas: Candy,
  Jardinagem: Sprout,
  Açougue: Beef,
};

export function iconeCategoria(nome: string): LucideIcon {
  return ICONES[nome] || ShoppingCart;
}
