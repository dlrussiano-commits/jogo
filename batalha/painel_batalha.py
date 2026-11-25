
import json
import math

import pygame

from config import (
    PASTA_BATALHA, SPRITE_JOGADOR_BATALHA, LARGURA_JOGO, ALTURA_JOGO, FRAMES_BARRA_HP,
)
from interface.fonte_bitmap import FonteBitmap, Digitos

                                                                                        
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
            quadros = []
            for numero in (0, 1):
                caminho = f"criaturas/{especie_id}_{lado}_{numero}.png"
                quadros.append(self._carregar(caminho))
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
        layout = self.layout
        origem_x = layout["pos"][0] + int(self.deslizamento * layout["deslocamento"])
        origem_y = layout["pos"][1]
        tela.blit(self.imagem, (origem_x, origem_y))

        criatura = self.criatura
        self.rec.fonte.desenhar(
            tela, criatura.nome, origem_x + layout["nome"][0], origem_y + layout["nome"][1]
        )
        self.rec.digitos.desenhar(
            tela, criatura.nivel, origem_x + layout["nivel"][0], origem_y + layout["nivel"][1]
        )

        self._desenhar_barras_e_numeros(tela, layout, origem_x, origem_y)

    def _desenhar_barras_e_numeros(self, tela, layout, origem_x, origem_y):
        self._desenhar_barra_hp(tela, layout, origem_x, origem_y)
        criatura = self.criatura

        if layout["barra_exp"]:
            x_exp, y_exp, largura_exp = layout["barra_exp"]
            cores_exp = self.rec.cores_hp["exp"]
            pixels_exp_cheios = int(largura_exp * criatura.progresso_exp)
            self._desenhar_barra(
                tela, origem_x + x_exp, origem_y + y_exp, largura_exp,
                pixels_exp_cheios, 1, cores_exp["borda"], cores_exp["cheio"],
                COR_EXP_VAZIA, COR_EXP_VAZIA)

        if layout["numeros_hp"]:
            x_hp_atual, x_hp_maximo, y_numeros_hp = layout["numeros_hp"]
            hp_atual = math.ceil(self.hp_exibido)
            self.rec.digitos.desenhar(
                tela, hp_atual, origem_x + x_hp_atual, origem_y + y_numeros_hp,
                alinhar_direita=True)
            self.rec.digitos.desenhar(
                tela, criatura.hp_max, origem_x + x_hp_maximo, origem_y + y_numeros_hp)

    def _desenhar_barra_hp(self, tela, layout, origem_x, origem_y):
        criatura = self.criatura
        x_barra_hp, y_barra_hp, largura_hp = layout["barra_hp"]
        fracao_hp = self.hp_exibido / criatura.hp_max
        pixels_hp_cheios = 0
        if self.hp_exibido > 0:
            pixels_hp_cheios = max(1, int(largura_hp * fracao_hp))
        cores_hp = cor_hp(self.rec.cores_hp, fracao_hp)
        cores_hp_vazio = self.rec.cores_hp["hp_vazio"]
        self._desenhar_barra(
            tela, origem_x + x_barra_hp, origem_y + y_barra_hp, largura_hp,
            pixels_hp_cheios, 2, cores_hp["borda"], cores_hp["cheio"],
            cores_hp_vazio["sombra"], cores_hp_vazio["cheio"])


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
