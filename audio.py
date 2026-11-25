import json
import logging
from pathlib import Path

import pygame

from config import PASTA_AUDIO, VOLUME_EFEITOS, VOLUME_GERAL, VOLUME_MUSICA, caminho_recurso


class Audio:
    def __init__(self):
        self.mudo = False
        self.ativo = False
        self._avisos = set()
        self._sons = {}
        self._musica_atual = None
        self._musica_pendente = None
        self._fade_em_curso = False
        self._dados = {"musicas": {}, "efeitos": {}}
        self._ler_mapa()
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
            self.ativo = pygame.mixer.get_init() is not None
        except pygame.error as erro:
            self._avisar("mixer", f"Áudio desativado: {erro}")

    def _avisar(self, chave, mensagem):
        if chave not in self._avisos:
            self._avisos.add(chave)
            logging.getLogger("JogoUFRPE").warning(mensagem)

    def _ler_mapa(self):
        caminho = caminho_recurso("dados", "audio.json")
        try:
            self._dados = json.loads(caminho.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as erro:
            self._avisar("mapa_audio", f"Configuração de áudio indisponível: {erro}")

    def _caminho_musica(self, nome):
        musicas = self._dados.get("musicas", {})
        if nome.startswith("mapa:"):
            arquivo = musicas.get("mapas", {}).get(nome[5:])
        else:
            arquivo = musicas.get(nome)
        return Path(PASTA_AUDIO / arquivo) if arquivo else None

    def tocar_musica(self, nome, fade=500):
        if not self.ativo:
            return
        caminho = self._caminho_musica(nome)
        if caminho is None:
            self._avisar(f"musica:{nome}", f"Não há música configurada para '{nome}'.")
            return
        if not caminho.is_file():
            self._avisar(f"arquivo:{caminho}", f"Arquivo de áudio ausente: {caminho}")
            return
        self._tocar_pedido(nome, caminho, fade)

    def _tocar_pedido(self, nome, caminho, fade):
        try:
            prazo, tratado = self._tratar_musica_pendente(nome, caminho, fade)
            if tratado:
                return
            if nome == self._musica_atual and not self._fade_em_curso:
                return
            duracao = max(0, int(fade))
            self._iniciar_ou_agendar(nome, caminho, duracao, prazo)
        except (pygame.error, OSError) as erro:
            self._avisar(f"tocar:{caminho}", f"Não foi possível tocar música: {erro}")

    def _iniciar_ou_agendar(self, nome, caminho, duracao, prazo):
        if self._musica_atual and duracao:
            if not self._fade_em_curso:
                pygame.mixer.music.fadeout(duracao)
                self._fade_em_curso = True
            self._musica_pendente = (nome, caminho, duracao)
            self._prazo_musica = prazo or (pygame.time.get_ticks() + duracao)
            return
        pygame.mixer.music.stop()
        self._iniciar_musica(nome, caminho, duracao)

    def _tratar_musica_pendente(self, nome, caminho, fade):
        if not self._musica_pendente:
            return None, False
        if nome == self._musica_pendente[0]:
            return None, True
        if nome != self._musica_atual or not self._fade_em_curso:
            return self._prazo_musica, False
        try:
            pygame.mixer.music.stop()
            self._iniciar_musica(nome, caminho, max(0, int(fade)))
        except (pygame.error, OSError) as erro:
            self._avisar(f"tocar:{caminho}", f"Não foi possível tocar música: {erro}")
        return None, True

    def _iniciar_musica(self, nome, caminho, fade):
        pygame.mixer.music.load(caminho)
        pygame.mixer.music.set_volume(0 if self.mudo else VOLUME_GERAL * VOLUME_MUSICA)
        pygame.mixer.music.play(-1, fade_ms=fade)
        self._musica_atual = nome
        self._musica_pendente = None
        self._fade_em_curso = False

    def parar_musica(self, fade=0):
        self._musica_pendente = None
        self._musica_atual = None
        self._fade_em_curso = False
        if not self.ativo:
            return
        try:
            if fade:
                pygame.mixer.music.fadeout(max(0, int(fade)))
            else:
                pygame.mixer.music.stop()
        except pygame.error as erro:
            self._avisar("parar_musica", f"Não foi possível parar a música: {erro}")

    def efeito(self, nome):
        if not self.ativo:
            return
        arquivo = self._dados.get("efeitos", {}).get(nome)
        if not arquivo:
            self._avisar(f"efeito:{nome}", f"Não há efeito configurado para '{nome}'.")
            return
        caminho = Path(PASTA_AUDIO / arquivo)
        try:
            som = self._obter_som(nome, caminho)
            if som is None:
                return
            som.set_volume(0 if self.mudo else VOLUME_GERAL * VOLUME_EFEITOS)
            som.play()
        except (pygame.error, OSError) as erro:
            self._avisar(f"efeito_erro:{nome}", f"Não foi possível tocar o efeito '{nome}': {erro}")

    def _obter_som(self, nome, caminho):
        if nome in self._sons:
            return self._sons[nome]
        if not caminho.is_file():
            self._avisar(f"arquivo:{caminho}", f"Arquivo de áudio ausente: {caminho}")
            return None
        self._sons[nome] = pygame.mixer.Sound(caminho)
        return self._sons[nome]

    def alternar_mudo(self):
        self.mudo = not self.mudo
        if not self.ativo:
            return self.mudo
        try:
            pygame.mixer.music.set_volume(0 if self.mudo else VOLUME_GERAL * VOLUME_MUSICA)
            for som in self._sons.values():
                som.set_volume(0 if self.mudo else VOLUME_GERAL * VOLUME_EFEITOS)
        except pygame.error as erro:
            self._avisar("volume", f"Não foi possível ajustar o volume: {erro}")
        return self.mudo

    def atualizar(self):
        if not self.ativo or self._musica_pendente is None:
            return
        if pygame.time.get_ticks() < self._prazo_musica:
            return
        nome, caminho, fade = self._musica_pendente
        try:
            self._iniciar_musica(nome, caminho, fade)
        except (pygame.error, OSError) as erro:
            self._musica_pendente = None
            self._avisar(f"tocar:{caminho}", f"Não foi possível tocar música: {erro}")
