
import pygame

from config import (
    LARGURA_JOGO, ALTURA_JOGO, ESCALA, FPS, FONTE_TAMANHO,
)
from dados import DADOS
from mundo.mundo import Mundo
from mundo.personagens import Jogador, carregar_quadros
from mundo.estados import EstadoMapa
from interface.menus import EstadoInicial
from criaturas import Criatura
from batalha.painel_batalha import RecursosBatalha
from salvamento import ServicoSave
from audio import Audio


class Jogo:
    def __init__(self):
        pygame.init()
        self.audio = Audio()
        self.janela = pygame.display.set_mode((LARGURA_JOGO * ESCALA, ALTURA_JOGO * ESCALA))
        pygame.display.set_caption("Jogo UFRPE")
        self.relogio = pygame.time.Clock()
        self.tela = pygame.Surface((LARGURA_JOGO, ALTURA_JOGO))
        self.fonte = pygame.font.Font(None, FONTE_TAMANHO)

        quadros = carregar_quadros()
        self.mundo = Mundo(quadros)
        self.jogador = self._criar_jogador(quadros)

                                                                                            
        self.equipe = self._criar_equipe()
        self.recursos_batalha = RecursosBatalha()

                                                                                           
        inicio = DADOS.inicio
                                                                                     
        self.mochila = dict(inicio["mochila"])
        self.caixa = []
        self.flags_captura = {}
        self.tempo_jogo = 0.0
        self.save = ServicoSave()

        self.mostrar_grade = False
        self.rodando = True
        self.pilha = [EstadoMapa(self), EstadoInicial(self)]
        self.audio.tocar_musica(f"mapa:{self.mundo.mapa.nome}", fade=0)

    def _criar_jogador(self, quadros):
        inicio = DADOS.inicio
        spawn = self.mundo.mapa.spawn_inicial
        if spawn is None:
            print("Aviso: objeto 'spawn_inicial' não encontrado; usando posição padrão.")
            tile_x, tile_y = inicio["tile"]
            olhando = inicio["olhando"]
        else:
            tile_x, tile_y, olhando = spawn

        jogador = Jogador(tile_x, tile_y, quadros, self.mundo.mapa)
        jogador.olhando = olhando
        return jogador

    def _criar_equipe(self):
        return [
            Criatura(dados["especie"], dados["nivel"], dados["progresso_exp"])
            for dados in DADOS.inicio["equipe"]
        ]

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
                elif evento.type == pygame.KEYDOWN and evento.key == pygame.K_m:
                    self.audio.alternar_mudo()
                else:
                    self.estado_atual.tratar_evento(evento)

                                               
            self.estado_atual.atualizar()
            self.audio.atualizar()

                         
            self._desenhar()

                        
            pygame.transform.scale(self.tela, self.janela.get_size(), self.janela)
            pygame.display.flip()

                        
            self.tempo_jogo += self.relogio.tick(FPS) / 1000

        pygame.quit()
