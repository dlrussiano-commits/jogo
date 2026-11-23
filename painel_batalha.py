   
                                                                                        

                                                                           
                                                                    
                                                                                   
                                                                                       

                 
   
import json
import math

import pygame

from config import (
    PASTA_BATALHA, SPRITE_JOGADOR_BATALHA, LARGURA_JOGO, ALTURA_JOGO, FRAMES_BARRA_HP,
)
from fonte_bitmap import FonteBitmap, Digitos

                                                                                        
PLATAFORMA_INIMIGO = (120, 62)                                                        
INIMIGO_CENTRO_X = 181                                                   
INIMIGO_PES_Y = 80                                                
ALIADO_CENTRO_X = 64
ALIADO_PES_Y = 150                                                                        

                                                                               
                                                                
CAIXAS = {
    "inimigo": {
        "pos": (6, 12),                                         
        "deslocamento": -140,                                                                    
        "nome": (8, 7),
        "nivel": (83, 9),                                                                           
        "barra_hp": (50, 24, 48),                                                    
        "barra_exp": None,
        "numeros_hp": None,
    },
    "aliado": {
        "pos": (128, 97),
        "deslocamento": 140,
        "nome": (22, 8),
        "nivel": (105, 10),
        "barra_hp": (72, 25, 48),
        "barra_exp": (24, 42, 96),                                        
        "numeros_hp": (90, 99, 31),                                                       
    },
}
COR_EXP_VAZIA = (73, 73, 73)


def cor_hp(cores_hp, fracao):
                                                                                              
    if fracao > 0.5:
        return cores_hp["hp_verde"]
    if fracao >= 0.2:
        return cores_hp["hp_amarelo"]
    return cores_hp["hp_vermelho"]


class SpriteBatalha:
       
                                                                                           
                                                                                        
                                                              
       
    def __init__(self, quadros):
        self.quadros = quadros
        area = quadros[0].get_bounding_rect()
        for quadro in quadros[1:]:
            area = area.union(quadro.get_bounding_rect())
        self.area = area

    def desenhar(self, tela, numero_quadro, centro_x, pes_y):
        imagem = self.quadros[numero_quadro % len(self.quadros)]
        tela.blit(imagem, (centro_x - self.area.centerx, pes_y - self.area.bottom))


class RecursosBatalha:
    def __init__(self):
        self.fonte = FonteBitmap(PASTA_BATALHA / "fonte")
        self.digitos = Digitos(PASTA_BATALHA / "interface")
        self.imagens_caixa = {
            "inimigo": self._carregar("interface/hp_inimigo_vazio.png"),
            "aliado": self._carregar("interface/hp_jogador_vazio.png"),
        }
        self.plataforma = self._carregar("interface/plataforma_inimigo.png")
        self.jogador = SpriteBatalha([self._carregar(f"treinadores/{SPRITE_JOGADOR_BATALHA}")])
        cores = json.loads((PASTA_BATALHA / "interface" / "cores_hp.json").read_text(encoding="utf-8"))
        self.cores_hp = cores
        self._criaturas = {}                                         
        self.bola = criar_bola()                     

    @staticmethod
    def _carregar(caminho):
        arquivo = PASTA_BATALHA / caminho
        if not arquivo.exists():
            raise FileNotFoundError(
                f"Falta a imagem {arquivo}. Descompacte sprites_batalha.zip dentro de assets/batalha/."
            )
        return pygame.image.load(arquivo).convert_alpha()

    def sprite_criatura(self, especie_id, lado):
                                                                                            
        chave = (especie_id, lado)
        if chave not in self._criaturas:
            quadros = [self._carregar(f"criaturas/{especie_id}_{lado}_{n}.png") for n in (0, 1)]
            self._criaturas[chave] = SpriteBatalha(quadros)
        return self._criaturas[chave]


class CaixaStatus:
       
                                                                                          
                                                                                       
                                                                       
       
    def __init__(self, recursos, criatura, lado):
        self.rec = recursos
        self.criatura = criatura
        self.lado = lado
        self.layout = CAIXAS[lado]
        self.imagem = recursos.imagens_caixa[lado]
        self.hp_exibido = float(criatura.hp)
        self.deslizamento = 1.0                                                    
        self.visivel = False

    @property
    def animando(self):
        return abs(self.hp_exibido - self.criatura.hp) > 0.01

    def entrar(self):
        self.visivel = True

    def atualizar(self):
        if self.visivel and self.deslizamento > 0:
            self.deslizamento = max(0.0, self.deslizamento - 1 / 12)
        if self.animando:
            passo = self.criatura.hp_max / FRAMES_BARRA_HP
            if self.hp_exibido > self.criatura.hp:
                self.hp_exibido = max(self.criatura.hp, self.hp_exibido - passo)
            else:
                self.hp_exibido = min(self.criatura.hp, self.hp_exibido + passo)

    def _desenhar_barra(self, tela, x, y, largura, pixels_cheios, altura_cheio,
                        cor_borda, cor_cheio, cor_vazio_borda, cor_vazio_cheio):
                                                                                         
        vazios = largura - pixels_cheios
        tela.fill(cor_borda, (x, y, pixels_cheios, 1))
        tela.fill(cor_cheio, (x, y + 1, pixels_cheios, altura_cheio))
        tela.fill(cor_vazio_borda, (x + pixels_cheios, y, vazios, 1))
        tela.fill(cor_vazio_cheio, (x + pixels_cheios, y + 1, vazios, altura_cheio))

    def desenhar(self, tela):
        if not self.visivel:
            return
        lay = self.layout
        ox = lay["pos"][0] + int(self.deslizamento * lay["deslocamento"])
        oy = lay["pos"][1]
        tela.blit(self.imagem, (ox, oy))

        c = self.criatura
        self.rec.fonte.desenhar(tela, c.nome, ox + lay["nome"][0], oy + lay["nome"][1])
        self.rec.digitos.desenhar(tela, c.nivel, ox + lay["nivel"][0], oy + lay["nivel"][1])

                                                                                              
        bx, by, largura = lay["barra_hp"]
        fracao = self.hp_exibido / c.hp_max
        cheios = 0 if self.hp_exibido <= 0 else max(1, int(largura * fracao))
        cores = cor_hp(self.rec.cores_hp, fracao)
        vazio = self.rec.cores_hp["hp_vazio"]
        self._desenhar_barra(tela, ox + bx, oy + by, largura, cheios, 2,
                             cores["borda"], cores["cheio"], vazio["sombra"], vazio["cheio"])

        if lay["barra_exp"]:
            ex, ey, elargura = lay["barra_exp"]
            exp = self.rec.cores_hp["exp"]
            cheios_exp = int(elargura * c.progresso_exp)
            self._desenhar_barra(tela, ox + ex, oy + ey, elargura, cheios_exp, 1,
                                 exp["borda"], exp["cheio"], COR_EXP_VAZIA, COR_EXP_VAZIA)

        if lay["numeros_hp"]:
            fim_atual, inicio_max, ny = lay["numeros_hp"]
            atual = math.ceil(self.hp_exibido)
            self.rec.digitos.desenhar(tela, atual, ox + fim_atual, oy + ny, alinhar_direita=True)
            self.rec.digitos.desenhar(tela, c.hp_max, ox + inicio_max, oy + ny)


def criar_bola():
       
                                                                                     
                                                                                      
                                                                                          
       
    tamanho = 12
    bola = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    centro = (tamanho // 2, tamanho // 2)
    pygame.draw.circle(bola, (240, 240, 240), centro, 6)                                 
    pygame.draw.rect(bola, (220, 50, 50), (0, 0, tamanho, 6))                               
    pygame.draw.circle(bola, (40, 40, 40), centro, 6, 1)                              
    recorte = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.circle(recorte, (255, 255, 255, 255), centro, 6)
    bola.blit(recorte, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)                          
    pygame.draw.line(bola, (40, 40, 40), (0, 5), (tamanho, 5), 2)                          
    pygame.draw.circle(bola, (248, 248, 248), centro, 2)                           
    pygame.draw.circle(bola, (40, 40, 40), centro, 2, 1)
    return bola


def criar_fundo():
                                                                                
    fundo = pygame.Surface((LARGURA_JOGO, ALTURA_JOGO))
    fundo.fill((176, 216, 240))
    pygame.draw.rect(fundo, (128, 192, 112), (0, 88, LARGURA_JOGO, ALTURA_JOGO - 88))
    pygame.draw.rect(fundo, (96, 160, 88), (0, 88, LARGURA_JOGO, 2))
    chao = pygame.Rect(2, 128, 124, 28)
    pygame.draw.ellipse(fundo, (152, 208, 128), chao)
    pygame.draw.ellipse(fundo, (96, 160, 88), chao, 2)
    return fundo
