   
                                                                                          
                              

                                                                        
                                                                                               

                                                                                       
                                                                                             
   
import pygame

from config import (
    TILE, VELOCIDADE, PASTA_ASSETS, ARQUIVOS_JOGADOR,
    BAIXO, CIMA, ESQUERDA, DIREITA,
)
from utilidades import sinal


def carregar_quadros():
       
                                                          
                                                     
                                                   
       
    quadros = {}
    for direcao, nomes in ARQUIVOS_JOGADOR.items():
        caminhos = [PASTA_ASSETS / nome for nome in nomes]
        if all(c.exists() for c in caminhos):
            quadros[direcao] = [pygame.image.load(c).convert_alpha() for c in caminhos]

    if CIMA not in quadros:
        quadros[CIMA] = quadros[BAIXO]

    quadros[ESQUERDA] = [pygame.transform.flip(q, True, False) for q in quadros[DIREITA]]
    return quadros


def desenhar_personagem(tela, imagem, x, y, camera_x, camera_y):
                                                                                         
    largura, altura = imagem.get_size()
    mundo_x = x + (TILE - largura) // 2
    mundo_y = y + TILE - altura
    tela.blit(imagem, (mundo_x - camera_x, mundo_y - camera_y))


class Personagem:
       
                                                                         
                                                            
                                                                                             
                                                      
                                                                  
                                                                       

                                                                                         
                                          
       
    quer_batalhar = False                                                             

    def __init__(self, tile_x, tile_y, quadros=None, olhando=BAIXO):
        self.tile_x = tile_x
        self.tile_y = tile_y
        self.x = tile_x * TILE
        self.y = tile_y * TILE
        self.quadros = quadros
        self.olhando = olhando
        self.andando = False
        self.pe = 0                                                                             
        self.chegou_ao_tile = False                                                   

    def comecar_passo(self, dx, dy):
                                                                           
        self.tile_x += dx
        self.tile_y += dy
        self.andando = True
        self.pe = 1 - self.pe

    def avancar_passo(self):
                                                                                                
        self.chegou_ao_tile = False
        if not self.andando:
            return
        alvo_x = self.tile_x * TILE
        alvo_y = self.tile_y * TILE
        self.x += sinal(alvo_x - self.x) * VELOCIDADE
        self.y += sinal(alvo_y - self.y) * VELOCIDADE
        if self.x == alvo_x and self.y == alvo_y:
            self.andando = False
            self.chegou_ao_tile = True

    def olhar_para(self, alvo):
                                                                                   
        dx = alvo.tile_x - self.tile_x
        dy = alvo.tile_y - self.tile_y
        if abs(dx) > abs(dy):
            self.olhando = (sinal(dx), 0)
        elif dy != 0:
            self.olhando = (0, sinal(dy))

    def imagem_atual(self):
                                                                          
        quadro = 0
        if self.andando:
            restante = abs(self.tile_x * TILE - self.x) + abs(self.tile_y * TILE - self.y)
            percorrido = TILE - restante
            if percorrido < TILE // 2:
                quadro = 1 + self.pe
        return self.quadros[self.olhando][quadro]

    def y_dos_pes(self):
        return self.y + TILE

    def desenhar(self, tela, camera_x, camera_y):
        desenhar_personagem(tela, self.imagem_atual(), self.x, self.y, camera_x, camera_y)


class NPC(Personagem):
                                          
    def __init__(self, tile_x, tile_y, imagem, falas):
        super().__init__(tile_x, tile_y)                              
        self.imagem = imagem
        self.falas = falas

    def imagem_atual(self):
        return self.imagem


class Treinador(Personagem):
       
                                                             

                                                                         
                                                                     
                                                                    

                                                                                    
                                                                 
       
    def __init__(self, id, nome, tile_x, tile_y, olhando, alcance, quadros, mapa,
                 falas_antes, falas_derrota, falas_depois, equipe):
        super().__init__(tile_x, tile_y, quadros, olhando)
        self.id = id
        self.nome = nome
        self.alcance = alcance
        self.mapa = mapa                                                                    
        self.falas_antes = falas_antes                                   
        self.falas_derrota = falas_derrota                       
        self.falas_depois = falas_depois                                                
        self.equipe = equipe                                                     
        self.posto = (tile_x, tile_y, olhando)                                      
        self.derrotado = False

    @property
    def quer_batalhar(self):
        return not self.derrotado

    @property
    def falas(self):
        return self.falas_depois

    def distancia_ate(self, jogador):
           
                                                                                       
                                                                      
                                          
                                                                                      
           
        dx, dy = self.olhando
        for passo in range(1, self.alcance + 1):
            tile = (self.tile_x + dx * passo, self.tile_y + dy * passo)
            if tile == (jogador.tile_x, jogador.tile_y):
                return passo
            if not self.mapa.eh_livre(*tile):
                return None
        return None

    def voltar_ao_posto(self):
                                                                                          
        tile_x, tile_y, olhando = self.posto
        self.mapa.desbloquear(self.tile_x, self.tile_y)
        self.tile_x, self.tile_y = tile_x, tile_y
        self.x, self.y = tile_x * TILE, tile_y * TILE
        self.andando = False
        self.olhando = olhando
        self.mapa.bloquear(tile_x, tile_y)

    def dar_passo(self):
                                                                                   
        dx, dy = self.olhando
        self.mapa.desbloquear(self.tile_x, self.tile_y)
        self.comecar_passo(dx, dy)
        self.mapa.bloquear(self.tile_x, self.tile_y)


class Jogador(Personagem):
                                                                       
    def __init__(self, tile_x, tile_y, quadros, mapa):
        super().__init__(tile_x, tile_y, quadros)                                           
        self.mapa = mapa

    def teletransportar(self, tile_x, tile_y, olhando=None):
                                                                            
        self.tile_x = tile_x
        self.tile_y = tile_y
        self.x = tile_x * TILE
        self.y = tile_y * TILE
        self.andando = False
        if olhando is not None:
            self.olhando = olhando

    def atualizar(self, direcao):
        dx, dy = direcao
        if not self.andando and (dx != 0 or dy != 0):
            self.olhando = direcao
            if self.mapa.eh_livre(self.tile_x + dx, self.tile_y + dy):
                self.comecar_passo(dx, dy)
        self.avancar_passo()


def chave_profundidade(objeto):
    return objeto.y_dos_pes()


def npc_na_frente(jogador, npcs):
       
                                                                                   
                                                                        
       
    if jogador.andando:
        return None
    frente_x = jogador.tile_x + jogador.olhando[0]
    frente_y = jogador.tile_y + jogador.olhando[1]
    for npc in npcs:
        if npc.tile_x == frente_x and npc.tile_y == frente_y:
            return npc
    return None
