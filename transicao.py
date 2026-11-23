   
                                                               

                       
                                                                                         
                                                                        
                                                       
                                                     
   
import pygame

from config import LARGURA_JOGO, ALTURA_JOGO, VELOCIDADE_FADE


class Transicao:
    def __init__(self):
        self.ativa = False
        self.escurecendo = True
        self.opacidade = 0                                                           
        self.acao = None
        self.veu = pygame.Surface((LARGURA_JOGO, ALTURA_JOGO))                   

    def iniciar(self, acao):
                                                                                           
        if self.ativa:
            return
        self.ativa = True
        self.escurecendo = True
        self.opacidade = 0
        self.acao = acao

    def atualizar(self):
        if not self.ativa:
            return
        if self.escurecendo:
            self.opacidade = min(255, self.opacidade + VELOCIDADE_FADE)
            if self.opacidade == 255:
                self.acao()                                                        
                self.escurecendo = False
        else:
            self.opacidade = max(0, self.opacidade - VELOCIDADE_FADE)
            if self.opacidade == 0:
                self.ativa = False

    def desenhar(self, tela):
        if self.ativa and self.opacidade > 0:
            self.veu.set_alpha(self.opacidade)
            tela.blit(self.veu, (0, 0))
