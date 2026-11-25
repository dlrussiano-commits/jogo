
from config import PASTA_MAPAS, BAIXO
from mundo.mapa import Mapa
from mundo.personagens import NPC, Treinador
from criaturas import Criatura
from utilidades import tingir
from dados import DADOS

                                                              
                                                                            
def tingir_quadros(quadros, cor):
                                                                                           
    return {direcao: [tingir(imagem, cor) for imagem in lista] for direcao, lista in quadros.items()}


class Mundo:
    def __init__(self, quadros):
        self.quadros = quadros
        self.guardados = {}                                         
        self._treinadores_derrotados = set()
        self.mapa = None
        self.npcs = []
        self.trocar(DADOS.inicio["mapa"])

    def trocar(self, nome):
        if nome not in self.guardados:
            self.guardados[nome] = self._criar(nome)
        self.mapa, self.npcs = self.guardados[nome]

    def ids_treinadores_derrotados(self):
        return set(self._treinadores_derrotados)

    def marcar_derrotados(self, ids):
        self._treinadores_derrotados = set(ids)
        for _, pessoas in self.guardados.values():
            for pessoa in pessoas:
                if isinstance(pessoa, Treinador) and pessoa.id in self._treinadores_derrotados:
                    pessoa.derrotado = True

    def registrar_derrotado(self, identificador):
        self._treinadores_derrotados.add(identificador)
        for _, pessoas in self.guardados.values():
            for pessoa in pessoas:
                if isinstance(pessoa, Treinador) and pessoa.id == identificador:
                    pessoa.derrotado = True

    def _criar(self, nome):
        caminho = PASTA_MAPAS / nome
        if not caminho.exists():
            raise FileNotFoundError(
                f"Uma porta leva ao mapa '{nome}', mas ele não existe em {PASTA_MAPAS}."
            )
        mapa = Mapa(caminho)
        if mapa.encontros and nome not in DADOS.encontros:
            raise ValueError(
                f"O mapa '{nome}' tem a camada 'encontros' pintada, mas não há uma tabela "
                "para ele em dados/encontros.json."
            )
        parado_de_frente = self.quadros[BAIXO][0]
        npcs = []
        for dados in DADOS.personagens.get(nome, []):
            if dados["tipo"] == "npc":
                personagem = self._criar_npc(dados, mapa, parado_de_frente)
            else:
                personagem = self._criar_treinador(dados, nome, mapa)
            npcs.append(personagem)
        return mapa, npcs

    def _criar_npc(self, dados, mapa, imagem):
        tile_x, tile_y = dados["tile"]
        npc = NPC(tile_x, tile_y, tingir(imagem, dados["cor"]), dados["falas_depois"])
        mapa.bloquear(tile_x, tile_y)
        return npc

    def _criar_treinador(self, dados, nome_mapa, mapa):
        tile_x, tile_y = dados["tile"]
        if not mapa.eh_livre(tile_x, tile_y):
            raise ValueError(
                f"O treinador '{dados['id']}' está em ({tile_x}, {tile_y}) de '{nome_mapa}', "
                "mas esse tile está bloqueado. Escolha um tile livre."
            )
        treinador = Treinador(
            dados["id"], dados["nome"], tile_x, tile_y, dados["olhando"], dados["alcance"],
            tingir_quadros(self.quadros, dados["cor"]), mapa,
            dados["falas_antes"], dados["falas_derrota"], dados["falas_depois"],
            [Criatura(especie, nivel) for especie, nivel in dados["equipe"]],
            dados.get("curar_antes", False),
        )
        treinador.derrotado = treinador.id in self._treinadores_derrotados
        mapa.bloquear(tile_x, tile_y)
        return treinador
