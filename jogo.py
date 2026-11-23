   
                                                      
                                                                                         
   
import pygame

from config import (
    LARGURA_JOGO, ALTURA_JOGO, ESCALA, FPS, FONTE_TAMANHO, TILE_INICIAL, MOCHILA_INICIAL,
)
from mundo import Mundo
from personagens import Jogador, carregar_quadros
from estados import EstadoMapa
from criaturas import Criatura
from painel_batalha import RecursosBatalha


class Jogo:
    def __init__(self):
        pygame.init()
        self.janela = pygame.display.set_mode((LARGURA_JOGO * ESCALA, ALTURA_JOGO * ESCALA))
        self.relogio = pygame.time.Clock()
        self.tela = pygame.Surface((LARGURA_JOGO, ALTURA_JOGO))
        self.fonte = pygame.font.Font(None, FONTE_TAMANHO)

        quadros = carregar_quadros()
        self.mundo = Mundo(quadros)
        self.jogador = Jogador(*TILE_INICIAL, quadros, self.mundo.mapa)

                                                                                            
        self.equipe = [Criatura("treecko", 5, progresso_exp=0.35), Criatura("wurmple", 4)]
        self.recursos_batalha = RecursosBatalha()

                                                                                           
                                                                                     
        self.mochila = dict(MOCHILA_INICIAL)
        self.caixa = []

        self.mostrar_grade = False
        self.rodando = True
        self.pilha = [EstadoMapa(self)]                                               

    @property
    def estado_atual(self):
        return self.pilha[-1]

    def empilhar(self, estado):
        self.pilha.append(estado)

    def desempilhar(self):
        if len(self.pilha) > 1:                                         
            self.pilha.pop()

    def _desenhar(self):
                                                                                            
        inicio = len(self.pilha) - 1
        while inicio > 0 and self.pilha[inicio].transparente:
            inicio -= 1
        for estado in self.pilha[inicio:]:
            estado.desenhar(self.tela)

    def rodar(self):
        while self.rodando:
                                                    
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    self.rodando = False
                else:
                    self.estado_atual.tratar_evento(evento)

                                               
            self.estado_atual.atualizar()

                         
            self._desenhar()

                        
            pygame.transform.scale(self.tela, self.janela.get_size(), self.janela)
            pygame.display.flip()
            pygame.display.set_caption(
                f"Módulo 12 -{self.mundo.mapa.nome} - tile ({self.jogador.tile_x}, {self.jogador.tile_y})"
            )

                        
            self.relogio.tick(FPS)

        pygame.quit()
