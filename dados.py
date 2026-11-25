import json
from pathlib import Path

from config import caminho_recurso


VETORES_DIRECAO = {
    "cima": (0, -1),
    "baixo": (0, 1),
    "esquerda": (-1, 0),
    "direita": (1, 0),
}


class Golpe:
    def __init__(self, nome, tipo, poder, precisao, pp, prioridade=0, gasta_pp=True):
        self.nome = nome
        self.tipo = tipo
        self.poder = poder
        self.precisao = precisao
        self.pp = pp
        self.prioridade = prioridade
        self.gasta_pp = gasta_pp


class Especie:
    def __init__(self, identificador, nome, tipos, base, golpes, taxa_captura=255):
        self.id = identificador
        self.nome = nome
        self.tipos = tipos
        self.base = base
        self.golpes = golpes
        self.taxa_captura = taxa_captura


class DadosJogo:
    def __init__(self, golpes, especies, tipos, eficacia, especiais,
                 personagens, encontros, chance, inicio, itens):
        self.golpes = golpes
        self.especies = especies
        self.tipos_conhecidos = tipos
        self.eficacia = eficacia
        self.tipos_especiais = especiais
        self.personagens = personagens
        self.encontros = encontros
        self.chance_encontro_padrao = chance
        self.inicio = inicio
        self.itens = itens


def _ler_json(raiz, nome):
    caminho = raiz / "dados" / nome
    return json.loads(caminho.read_text(encoding="utf-8"))


def _carregar_golpes(registros):
    golpes = {}
    for identificador, dados in registros.items():
        golpe = Golpe(
            dados["nome"], dados["tipo"], dados["poder"], dados["precisao"],
            dados["pp"], dados.get("prioridade", 0), dados.get("gasta_pp", True),
        )
        golpes[identificador] = golpe
    return golpes


def _carregar_especies(registros):
    especies = {}
    for identificador, dados in registros.items():
        especies[identificador] = Especie(
            identificador,
            dados["nome"],
            tuple(dados.get("tipos", [])),
            dict(dados.get("base", {})),
            tuple(dados.get("golpes", [])),
            dados.get("taxa_captura", 255),
        )
    return especies


def _carregar_tipos(registros):
    conhecidos = set(registros.get("conhecidos", []))
    especiais = set(registros.get("especiais", []))
    eficacia = {}
    for entrada in registros.get("eficacia", []):
        chave = (entrada["ataque"], entrada["defesa"])
        eficacia[chave] = entrada["multiplicador"]
    return frozenset(conhecidos), frozenset(especiais), eficacia


def _carregar_encontros(registros):
    chance_padrao = registros.get("chance_padrao", 10)
    encontros = {}
    for mapa, tabela in registros.get("mapas", {}).items():
        opcoes = []
        for opcao in tabela.get("criaturas", []):
            opcoes.append(tuple(opcao))
        encontros[mapa] = {
            "chance": tabela.get("chance", chance_padrao),
            "criaturas": opcoes,
        }
    return chance_padrao, encontros


def _carregar_inicio(registros):
    dados = registros["inicio"]
    inicio = {
        "mapa": dados["mapa"],
        "tile": tuple(dados["tile"]),
        "olhando": VETORES_DIRECAO[dados["olhando"]],
        "mochila": dict(dados.get("mochila", {})),
        "equipe": [],
    }
    for criatura in dados.get("equipe", []):
        inicio["equipe"].append({
            "especie": criatura["especie"],
            "nivel": criatura["nivel"],
            "progresso_exp": criatura.get("progresso_exp", 0.0),
        })
    return inicio, registros.get("itens", {})


def _carregar_personagem(entrada):
    equipe = []
    for criatura in entrada.get("equipe", []):
        equipe.append((criatura["especie"], criatura["nivel"]))
    return {
        "id": entrada["id"],
        "tipo": entrada["tipo"],
        "nome": entrada.get("nome", ""),
        "tile": tuple(entrada["tile"]),
        "olhando": VETORES_DIRECAO[entrada["olhando"]],
        "alcance": entrada.get("alcance", 0),
        "cor": tuple(entrada["cor"]),
        "falas_antes": list(entrada.get("falas_antes", [])),
        "falas_derrota": list(entrada.get("falas_derrota", [])),
        "falas_depois": list(entrada.get("falas_depois", [])),
        "equipe": equipe,
    }


def _carregar_personagens(registros):
    personagens = {}
    for mapa, lista in registros.items():
        personagens[mapa] = []
        for entrada in lista:
            personagens[mapa].append(_carregar_personagem(entrada))
    return personagens


def carregar_dados(raiz=None):
    if raiz is None:
        raiz = caminho_recurso()
    raiz = Path(raiz)
    golpes = _carregar_golpes(_ler_json(raiz, "golpes.json"))
    especies = _carregar_especies(_ler_json(raiz, "especies.json"))
    tipos = _ler_json(raiz, "tipos.json")
    conhecidos, especiais, eficacia = _carregar_tipos(tipos)
    chance, encontros = _carregar_encontros(_ler_json(raiz, "encontros.json"))
    personagens = _carregar_personagens(_ler_json(raiz, "personagens.json"))
    inicio, itens = _carregar_inicio(_ler_json(raiz, "jogo.json"))

    return DadosJogo(
        golpes, especies, conhecidos, eficacia, especiais,
        personagens, encontros, chance, inicio, itens,
    )


DADOS = carregar_dados()
