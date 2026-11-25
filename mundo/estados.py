
import pygame

from config import TECLAS_AGIR, TECLAS_MENU
from mundo.camera import calcular_camera
from interface.dialogo import CaixaDialogo
from mundo.entrada import ler_direcao
from batalha.batalha import EstadoBatalha
from mundo.desafio import EstadoDesafio
from mundo.encontros import sortear_encontro
from mundo.estado_base import Estado
from mundo.personagens import chave_profundidade, npc_na_frente
from interface.menus import EstadoMenu
from mundo.transicao import Transicao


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
        if npc.pode_batalhar():
            self.jogo.empilhar(EstadoDesafio(self.jogo, npc))
        else:
            self.caixa.abrir(npc.falas)

    def _procurar_treinador(self):
                                                                                                        
        jogador = self.jogo.jogador
        for npc in self.jogo.mundo.npcs:
            if not npc.pode_batalhar():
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
        self.jogo.audio.efeito("porta")
        self.jogo.audio.tocar_musica(f"mapa:{self.jogo.mundo.mapa.nome}", fade=650)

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


