import json
from pathlib import Path

from config import CAMINHO_SAVE
from criaturas import Criatura
from dados import VETORES_DIRECAO


def _texto_direcao(direcao):
    for texto, vetor in VETORES_DIRECAO.items():
        if vetor == direcao:
            return texto


def _registro_criatura(criatura):
    pontos_golpe = []
    for golpe in criatura.golpes:
        pontos_golpe.append(golpe.pp)
    return {
        "especie": criatura.especie.id,
        "nivel": criatura.nivel,
        "hp": criatura.hp,
        "pp": pontos_golpe,
        "progresso_exp": criatura.progresso_exp,
    }


def _registros_criaturas(criaturas):
    registros = []
    for criatura in criaturas:
        registros.append(_registro_criatura(criatura))
    return registros


def criar_dados_save(jogo):
    return {
        "jogador": {
            "mapa": jogo.mundo.mapa.nome,
            "tile": [jogo.jogador.tile_x, jogo.jogador.tile_y],
            "olhando": _texto_direcao(jogo.jogador.olhando),
        },
        "equipe": _registros_criaturas(jogo.equipe),
        "treinadores_derrotados": sorted(jogo.mundo.ids_treinadores_derrotados()),
        "mochila": dict(jogo.mochila),
        "caixa": _registros_criaturas(jogo.caixa),
        "capturas": dict(jogo.flags_captura),
        "tempo_jogo": jogo.tempo_jogo,
    }


def _criar_criatura(registro):
    criatura = Criatura(registro["especie"], registro["nivel"], registro["progresso_exp"])
    criatura.hp = registro["hp"]
    for indice, golpe in enumerate(criatura.golpes):
        golpe.pp = registro["pp"][indice]
    return criatura


def _criar_criaturas(registros):
    criaturas = []
    for registro in registros:
        criaturas.append(_criar_criatura(registro))
    return criaturas


def aplicar_save(jogo, dados):
    jogador = dados["jogador"]
    jogo.mundo.marcar_derrotados(dados["treinadores_derrotados"])
    jogo.mundo.trocar(jogador["mapa"])
    jogo.jogador.mapa = jogo.mundo.mapa
    direcao = VETORES_DIRECAO[jogador["olhando"]]
    jogo.jogador.teletransportar(*jogador["tile"], direcao)
    jogo.equipe = _criar_criaturas(dados["equipe"])
    jogo.caixa = _criar_criaturas(dados["caixa"])
    jogo.mochila = dict(dados["mochila"])
    jogo.flags_captura = dict(dados["capturas"])
    jogo.tempo_jogo = dados["tempo_jogo"]


class ServicoSave:
    def __init__(self, caminho=None):
        self.caminho = Path(caminho) if caminho else CAMINHO_SAVE

    @property
    def existe(self):
        return self.caminho.is_file()

    def carregar(self):
        try:
            texto = self.caminho.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        return json.loads(texto)

    def excluir(self):
        if self.existe:
            self.caminho.unlink()

    def salvar(self, jogo):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        dados = criar_dados_save(jogo)
        texto = json.dumps(dados, ensure_ascii=False, indent=2)
        self.caminho.write_text(texto + "\n", encoding="utf-8")
