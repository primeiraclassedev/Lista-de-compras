from django.core.management.base import BaseCommand
from core.models import UnidadeMedida


UNIDADES_INICIAIS = [
    {"nome": "Unidade", "sigla": "un"},
    {"nome": "Caixa", "sigla": "cx"},
    {"nome": "Pacote", "sigla": "pct"},
    {"nome": "Quilo", "sigla": "kg"},
    {"nome": "Grama", "sigla": "g"},
    {"nome": "Litro", "sigla": "L"},
    {"nome": "Mililitro", "sigla": "ml"},
    {"nome": "Garrafa", "sigla": "gf"},
    {"nome": "Sachê", "sigla": "sch"},
    {"nome": "Copo", "sigla": "cp"},
    {"nome": "Frasco", "sigla": "fr"},
    {"nome": "Lata", "sigla": "lt"},
    {"nome": "Cartela", "sigla": "ct"},
    {"nome": "Fardo", "sigla": "fd"},
    {"nome": "Bandeja", "sigla": "bdj"},
    {"nome": "Dúzia", "sigla": "dz"},
    {"nome": "Maço", "sigla": "mç"},
    {"nome": "Rolo", "sigla": "rl"},
    {"nome": "Pote", "sigla": "pt"},
    {"nome": "Tubo", "sigla": "tb"},
]


class Command(BaseCommand):
    help = "Cria ou atualiza as unidades de medida iniciais do catálogo."

    def handle(self, *args, **options):
        criadas = 0
        atualizadas = 0

        for item in UNIDADES_INICIAIS:
            _, created = UnidadeMedida.objects.update_or_create(
                sigla=item["sigla"],
                defaults={"nome": item["nome"]},
            )
            if created:
                criadas += 1
            else:
                atualizadas += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Unidades processadas! Criadas: {criadas} | Atualizadas: {atualizadas}"
            )
        )