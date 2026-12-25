from django.core.management.base import BaseCommand
from core.models import Categoria


CATEGORIAS_INICIAIS = [
    {"nome": "Supermercado", "slug": "supermercado", "icone": "shopping-cart", "ordem": 1},
    {"nome": "Farmácia", "slug": "farmacia", "icone": "medical", "ordem": 2},
    {"nome": "Higiene Pessoal", "slug": "higiene-pessoal", "icone": "person", "ordem": 3},
    {"nome": "Faxina", "slug": "faxina", "icone": "sparkles", "ordem": 4},
    {"nome": "Bebidas", "slug": "bebidas", "icone": "wine", "ordem": 5},
    {"nome": "Pet Shop", "slug": "pet-shop", "icone": "paw", "ordem": 6},
    {"nome": "Descartáveis", "slug": "descartaveis", "icone": "restaurant", "ordem": 7},
    {"nome": "Hortifruti", "slug": "hortifruti", "icone": "leaf", "ordem": 8},
    {"nome": "Utilidades", "slug": "utilidades", "icone": "home", "ordem": 9},
    {"nome": "Ferramentas", "slug": "ferramentas", "icone": "construct", "ordem": 10},
    {"nome": "Especiarias e Granel", "slug": "especiarias-granel", "icone": "nutrition", "ordem": 11},
    {"nome": "Papelaria", "slug": "papelaria", "icone": "document-text", "ordem": 12},
    {"nome": "Eletrônicos", "slug": "eletronicos", "icone": "phone-portrait", "ordem": 13},
    {"nome": "Panificadora", "slug": "panificadora", "icone": "bread", "ordem": 14},
    {"nome": "Guloseimas", "slug": "guloseimas", "icone": "candy", "ordem": 15},
    {"nome": "Jardinagem", "slug": "jardinagem", "icone": "garden", "ordem": 16},
    {"nome": "Açougue", "slug": "acougue", "icone": "steak", "ordem": 17},
]


class Command(BaseCommand):
    help = "Cria ou atualiza as categorias iniciais do catálogo."

    def handle(self, *args, **options):
        criadas = 0
        atualizadas = 0

        for item in CATEGORIAS_INICIAIS:
            _, created = Categoria.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "nome": item["nome"],
                    "icone": item["icone"],
                    "ordem": item["ordem"],
                },
            )
            if created:
                criadas += 1
            else:
                atualizadas += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Categorias processadas! Criadas: {criadas} | Atualizadas: {atualizadas}"
            )
        )