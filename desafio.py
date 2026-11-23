   
                                                          

                                                                      

                                                                                   
                                                                             

                                                                                        
                             

                           
                                                                                      
   
import pygame

from config import (
    TILE, TECLAS_AGIR, FRAMES_EXCLAMACAO,
    COR_CAIXA_FUNDO, COR_CAIXA_BORDA,
)
from camera import calcular_camera
from dialogo import CaixaDialogo
from batalha import EstadoBatalha
from estado_base import Estado


class EstadoDesafio(Estado):
       
                    
                                                                                          
                                                             
                                                                    

                                                                                    
                                                             
       
    transparente = True

    def __init__(self, jogo, treinador, passos=0, avistou=False):
        super().__init__(jogo)
        self.treinador = treinador
        self.passos = passos                                                                 
        self.caixa = CaixaDialogo(jogo.fonte)
        if avistou:
            self.fase = "exclamacao"
            self.contador = FRAMES_EXCLAMACAO
        else:
            self._comecar_falas()

    def _comecar_falas(self):
        self.jogo.jogador.olhar_para(self.treinador)
        self.treinador.olhar_para(self.jogo.jogador)
        self.fase = "falando"
        self.caixa.abrir(self.treinador.falas_antes)

    def tratar_evento(self, evento):
        if self.fase != "falando" or evento.type != pygame.KEYDOWN:
            return
        if evento.key in TECLAS_AGIR:
            self.caixa.avancar()
            if not self.caixa.ativa:                                                   
                self.jogo.desempilhar()                                       
                self.jogo.empilhar(EstadoBatalha(self.jogo, self.treinador))

    def atualizar(self):
        if self.fase == "exclamacao":
            self.contador -= 1
            if self.contador <= 0:
                self.fase = "aproximando"

        elif self.fase == "aproximando":
            treinador = self.treinador
            treinador.avancar_passo()
            if not treinador.andando:                                                      
                if self.passos > 0:
                    treinador.dar_passo()
                    self.passos -= 1
                else:
                    self._comecar_falas()

    def _desenhar_exclamacao(self, tela):
        mapa = self.jogo.mundo.mapa
        camera_x, camera_y = calcular_camera(self.jogo.jogador, mapa)
        treinador = self.treinador
        topo = treinador.y + TILE - treinador.imagem_atual().get_height()                     
        centro_x = treinador.x + TILE // 2 - camera_x
        balao = pygame.Rect(centro_x - 6, topo - 16 - camera_y, 12, 14)
        pygame.draw.rect(tela, COR_CAIXA_FUNDO, balao, border_radius=2)
        pygame.draw.rect(tela, COR_CAIXA_BORDA, balao, 1, border_radius=2)
        texto = self.jogo.fonte.render("!", False, (200, 40, 40))
        tela.blit(texto, texto.get_rect(center=balao.center))

    def desenhar(self, tela):
        if self.fase == "exclamacao":
            self._desenhar_exclamacao(tela)
        self.caixa.desenhar(tela)
