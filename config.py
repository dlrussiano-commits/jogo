import os
import sys
from pathlib import Path

import pygame


LARGURA_JOGO = 256
ALTURA_JOGO = 192
ESCALA = 4
TILE = 16
FPS = 60
VELOCIDADE = 2

PASTA_RAIZ = Path(__file__).resolve().parent


def caminho_recurso(*partes):
    raiz = Path(getattr(sys, "_MEIPASS", PASTA_RAIZ))
    return raiz.joinpath(*partes)


def pasta_dados_usuario():
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
        return base / "JogoUFRPE"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "JogoUFRPE"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        return base / "jogo-ufrpe"


NOME_ARQUIVO_SAVE = "jogo.json"
CAMINHO_SAVE = pasta_dados_usuario() / NOME_ARQUIVO_SAVE

PASTA_ASSETS = caminho_recurso("assets")
PASTA_MAPAS = caminho_recurso("mapas")
PASTA_AUDIO = caminho_recurso("assets", "audio")
VOLUME_GERAL = 1.0
VOLUME_MUSICA = 0.55
VOLUME_EFEITOS = 0.8

CAMADA_CHAO = "chao"
CAMADA_OBJETOS = "objetos"
CAMADA_COPAS = "copas"
CAMADA_COLISAO = "colisao"
CAMADA_PORTAS = "portas"
CAMADA_ENCONTROS = "encontros"

MASCARA_GID = 0x1FFFFFFF
VELOCIDADE_FADE = 15

TECLAS_AGIR = (pygame.K_z, pygame.K_RETURN, pygame.K_SPACE)
TECLAS_MENU = (pygame.K_x, pygame.K_TAB)
TECLAS_VOLTAR = (pygame.K_x, pygame.K_ESCAPE, pygame.K_BACKSPACE)
MENU_LARGURA = 88
ALTURA_ITEM_MENU = 16
FRAMES_EXCLAMACAO = 40

PASTA_BATALHA = PASTA_ASSETS / "batalha"
SPRITE_JOGADOR_BATALHA = "ethan_costas.png"
FRAMES_MENSAGEM = 70
FRAMES_ANIMACAO_CRIATURA = 20
FRAMES_ENTRADA_CRIATURA = 100
CHANCE_CRITICO = 16
FRAMES_BARRA_HP = 90
COR_PAINEL_BATALHA = (48, 56, 88)
OPCOES_BATALHA = ("LUTAR", "MOCHILA", "EQUIPE", "FUGIR")
AREA_PAINEL_BATALHA = pygame.Rect(0, 144, LARGURA_JOGO, ALTURA_JOGO - 144)
CAIXA_PERGUNTA_BATALHA = pygame.Rect(4, 148, 112, 40)
CAIXA_OPCOES_BATALHA = pygame.Rect(120, 148, 132, 40)
CAIXA_GOLPES_BATALHA = pygame.Rect(4, 148, 172, 40)
CAIXA_INFO_GOLPE_BATALHA = pygame.Rect(178, 148, 74, 40)
CAIXA_EQUIPE_BATALHA = pygame.Rect(8, 6, 240, 134)

LIMITE_EQUIPE = 6
FRAMES_ARREMESSO_BOLA = 30
FRAMES_SACUDIDA_BOLA = 40

FONTE_TAMANHO = 16
COR_TEXTO = (40, 40, 40)
COR_CAIXA_FUNDO = (248, 248, 248)
COR_CAIXA_BORDA = (60, 60, 80)
LINHAS_POR_PAGINA = 2
ALTURA_LINHA = 14
CAIXA = pygame.Rect(4, 148, 248, 40)
MARGEM_TEXTO = 8
LARGURA_TEXTO = CAIXA.width - 2 * MARGEM_TEXTO

BAIXO = (0, 1)
CIMA = (0, -1)
ESQUERDA = (-1, 0)
DIREITA = (1, 0)

ARQUIVOS_JOGADOR = {
    BAIXO: ["jogador_baixo_0.png", "jogador_baixo_1.png", "jogador_baixo_2.png"],
    CIMA: ["jogador_cima_0.png", "jogador_cima_1.png", "jogador_cima_2.png"],
    DIREITA: ["jogador_direita_0.png", "jogador_direita_1.png", "jogador_direita_2.png"],
}
