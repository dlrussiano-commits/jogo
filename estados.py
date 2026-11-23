   
                                                                             
                                                                                  

                                               
                                                               
                                                                                                 
                                                                                        
                                                                                  
                                                                         

                                                                                    
                                                                      
   
import pygame

from config import (
    TECLAS_AGIR, TECLAS_MENU, TECLAS_VOLTAR, LARGURA_JOGO, MENU_LARGURA, ALTURA_ITEM_MENU,
    COR_TEXTO, COR_CAIXA_FUNDO, COR_CAIXA_BORDA,
)
from camera import calcular_camera
from dialogo import CaixaDialogo
from entrada import ler_direcao
from batalha import EstadoBatalha
from desafio import EstadoDesafio
from encontros import sortear_encontro
from estado_base import Estado
from personagens import chave_profundidade, npc_na_frente
from transicao import Transicao


class EstadoMapa(Estado):
                                                                                        

    def __init__(self, jogo):
        super().__init__(jogo)
        self.caixa = CaixaDialogo(jogo.fonte)
        self.transicao = Transicao()

    def _pode_abrir_menu(self):
        return not (self.jogo.jogador.andando or self.caixa.ativa or self.transicao.ativa)

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key == pygame.K_ESCAPE:
            self.jogo.rodando = False
        elif evento.key == pygame.K_g:
            self.jogo.mostrar_grade = not self.jogo.mostrar_grade
        elif evento.key in TECLAS_MENU:
            if self._pode_abrir_menu():
                self.jogo.empilhar(EstadoMenu(self.jogo))
        elif evento.key in TECLAS_AGIR and not self.transicao.ativa:
            if self.caixa.ativa:
                self.caixa.avancar()
            else:
                self._conversar()

    def _conversar(self):
                                                                                      
        jogador = self.jogo.jogador
        npc = npc_na_frente(jogador, self.jogo.mundo.npcs)
        if npc is None:
            return
        npc.olhar_para(jogador)
        if npc.quer_batalhar:                                                         
            self.jogo.empilhar(EstadoDesafio(self.jogo, npc))
        else:
            self.caixa.abrir(npc.falas)

    def _procurar_treinador(self):
                                                                                                        
        jogador = self.jogo.jogador
        for npc in self.jogo.mundo.npcs:
            if not npc.quer_batalhar:
                continue
            distancia = npc.distancia_ate(jogador)
            if distancia is not None:
                                                                                         
                self.jogo.empilhar(EstadoDesafio(self.jogo, npc, passos=distancia - 1, avistou=True))
                return True
        return False

    def _procurar_encontro(self):
           
                                                                                         
                                                                                        
           
        jogador = self.jogo.jogador
        mapa = self.jogo.mundo.mapa
        if (jogador.tile_x, jogador.tile_y) not in mapa.encontros:
            return
        selvagem = sortear_encontro(mapa.nome)
        if selvagem is not None:
            self.jogo.empilhar(EstadoBatalha(self.jogo, selvagem=selvagem))

    def _atravessar(self, porta):
                                                                                             
        self.jogo.mundo.trocar(porta.destino)
        self.jogo.jogador.mapa = self.jogo.mundo.mapa
        self.jogo.jogador.teletransportar(porta.x, porta.y, porta.olhando)

    def atualizar(self):
        jogador = self.jogo.jogador
        parado = self.caixa.ativa or self.transicao.ativa
        direcao = (0, 0) if parado else ler_direcao()
        jogador.atualizar(direcao)

                                                                     
        porta = self.jogo.mundo.mapa.portas.get((jogador.tile_x, jogador.tile_y))
        if porta and jogador.chegou_ao_tile:
            self.transicao.iniciar(lambda porta=porta: self._atravessar(porta))
        elif not parado and not jogador.andando:                                        
                                                                                                         
            if not self._procurar_treinador() and jogador.chegou_ao_tile:
                self._procurar_encontro()
        self.transicao.atualizar()

    def desenhar(self, tela):
        mapa = self.jogo.mundo.mapa
        jogador = self.jogo.jogador
        camera_x, camera_y = calcular_camera(jogador, mapa)

        mapa.desenhar_base(tela, camera_x, camera_y, self.jogo.mostrar_grade)                   

        personagens = self.jogo.mundo.npcs + [jogador]
        personagens.sort(key=chave_profundidade)
        for personagem in personagens:
            personagem.desenhar(tela, camera_x, camera_y)

        mapa.desenhar_copas(tela, camera_x, camera_y)                                              
        self.caixa.desenhar(tela)
        self.transicao.desenhar(tela)


class EstadoMenu(Estado):
                                                                   
    transparente = True

    def __init__(self, jogo):
        super().__init__(jogo)
        self.caixa = CaixaDialogo(jogo.fonte)                                 
                                                                   
        self.opcoes = [
            ("EQUIPE", self._em_breve),
            ("MOCHILA", self._em_breve),
            ("SALVAR", self._em_breve),
            ("SAIR", self._sair),
            ("FECHAR", self._fechar),
        ]
        self.indice = 0
        altura = 16 + len(self.opcoes) * ALTURA_ITEM_MENU
        self.retangulo = pygame.Rect(LARGURA_JOGO - MENU_LARGURA - 4, 4, MENU_LARGURA, altura)

    def _em_breve(self):
        self.caixa.abrir(["Esta opção chega em um módulo futuro."])

    def _sair(self):
        self.jogo.rodando = False

    def _fechar(self):
        self.jogo.desempilhar()

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if self.caixa.ativa:                                                        
            if evento.key in TECLAS_AGIR:
                self.caixa.avancar()
            return
        if evento.key in TECLAS_VOLTAR:
            self._fechar()
        elif evento.key in (pygame.K_UP, pygame.K_w):
            self.indice = (self.indice - 1) % len(self.opcoes)
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.indice = (self.indice + 1) % len(self.opcoes)
        elif evento.key in TECLAS_AGIR:
            self.opcoes[self.indice][1]()

    def desenhar(self, tela):
        pygame.draw.rect(tela, COR_CAIXA_FUNDO, self.retangulo)
        pygame.draw.rect(tela, COR_CAIXA_BORDA, self.retangulo, 2)
        for numero, (texto, _) in enumerate(self.opcoes):
            x = self.retangulo.x + 20
            y = self.retangulo.y + 8 + numero * ALTURA_ITEM_MENU
            tela.blit(self.jogo.fonte.render(texto, False, COR_TEXTO), (x, y))
            if numero == self.indice:                                                     
                sx, sy = self.retangulo.x + 9, y + 3
                pygame.draw.polygon(tela, COR_CAIXA_BORDA, [(sx, sy), (sx, sy + 8), (sx + 5, sy + 4)])
        self.caixa.desenhar(tela)
