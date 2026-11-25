
import random

from dados import DADOS
from criaturas import Criatura

TABELAS_ENCONTRO = DADOS.encontros


def sortear_encontro(nome_mapa, sorteio=random):

    tabela = TABELAS_ENCONTRO.get(nome_mapa)
    if tabela is None:
        return None
    chance = tabela.get("chance", DADOS.chance_encontro_padrao)
    if sorteio.randint(1, 100) > chance:
        return None
    opcoes = tabela["criaturas"]
    especie, nivel_min, nivel_max, _ = sorteio.choices(opcoes, weights=[o[3] for o in opcoes])[0]
    return Criatura(especie, sorteio.randint(nivel_min, nivel_max))
