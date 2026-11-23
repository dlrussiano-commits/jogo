   
                                                          
                                                    

                                                                                  
                                                                    
   
from config import PASTA_MAPAS, MAPA_INICIAL, BAIXO, ESQUERDA
from mapa import Mapa
from personagens import NPC, Treinador
from criaturas import Criatura
from utilidades import tingir
from encontros import TABELAS_ENCONTRO

                                                              
                                                                            
DADOS_NPCS = {
    "campus.tmj": [
        (19, 12, (255, 150, 150), [
            "Ei, calouro! Dá para ver de longe que você chegou agora.",
            "Um conselho: nunca deixe para estudar na véspera da prova.",
        ]),
        (10, 8, (170, 255, 170), [
            "Estou procurando a minha sala faz meia hora...",
            "Se você achar, me avisa!",
        ]),
    ],
    "interior_teste.tmj": [
        (3, 3, (255, 230, 150), [
            "Bem-vindo à secretaria!",
            "Para sair, é só pisar na porta lá embaixo.",
        ]),
    ],
}

                                               
                                                                                            
                                                                       
                                                                                                 
DADOS_TREINADORES = {
    "campus.tmj": [
        {
            "id": "veterano_campus",
            "nome": "Veterano",
            "tile": (26, 12),
            "olhando": ESQUERDA,
            "alcance": 5,
            "cor": (150, 170, 255),
            "falas_antes": [
                "Ei, calouro! Eu vi você passando!",
                "Todo calouro precisa passar por mim. Vamos batalhar!",
            ],
            "falas_derrota": [
                "Uau, você é bom! Perdi feio.",
            ],
            "falas_depois": [
                "Não vale reclamar, eu perdi limpo.",
                "Boa sorte no semestre!",
            ],
            "equipe": [("wurmple", 3), ("wurmple", 4)],                                            
        },
    ],
}


def tingir_quadros(quadros, cor):
                                                                                           
    return {direcao: [tingir(imagem, cor) for imagem in lista] for direcao, lista in quadros.items()}


class Mundo:
    def __init__(self, quadros):
        self.quadros = quadros
        self.guardados = {}                                         
        self.mapa = None
        self.npcs = []
        self.trocar(MAPA_INICIAL)

    def trocar(self, nome):
        if nome not in self.guardados:
            self.guardados[nome] = self._criar(nome)
        self.mapa, self.npcs = self.guardados[nome]

    def _criar(self, nome):
        caminho = PASTA_MAPAS / nome
        if not caminho.exists():
            raise FileNotFoundError(
                f"Uma porta leva ao mapa '{nome}', mas ele não existe em {PASTA_MAPAS}."
            )
        mapa = Mapa(caminho)
        if mapa.encontros and nome not in TABELAS_ENCONTRO:                       
            raise ValueError(
                f"O mapa '{nome}' tem a camada 'encontros' pintada, mas não há uma tabela "
                "para ele em TABELAS_ENCONTRO (encontros.py)."
            )
        parado_de_frente = self.quadros[BAIXO][0]
        npcs = []
        for tile_x, tile_y, cor, falas in DADOS_NPCS.get(nome, []):
            npc = NPC(tile_x, tile_y, tingir(parado_de_frente, cor), falas)
            mapa.bloquear(tile_x, tile_y)
            npcs.append(npc)

        for dados in DADOS_TREINADORES.get(nome, []):
            tile_x, tile_y = dados["tile"]
            if not mapa.eh_livre(tile_x, tile_y):
                raise ValueError(
                    f"O treinador '{dados['id']}' está em ({tile_x}, {tile_y}) de '{nome}', "
                    "mas esse tile está bloqueado. Escolha um tile livre."
                )
            treinador = Treinador(
                dados["id"], dados["nome"], tile_x, tile_y, dados["olhando"], dados["alcance"],
                tingir_quadros(self.quadros, dados["cor"]), mapa,
                dados["falas_antes"], dados["falas_derrota"], dados["falas_depois"],
                [Criatura(especie, nivel) for especie, nivel in dados["equipe"]],
            )
            mapa.bloquear(tile_x, tile_y)
            npcs.append(treinador)
        return mapa, npcs
