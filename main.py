                                                                                      
import logging
import sys
import traceback
from datetime import datetime

import pygame

from config import pasta_dados_usuario
from jogo import Jogo


def _configurar_log():
    try:
        pasta = pasta_dados_usuario()
        pasta.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(filename=pasta / "jogo.log", level=logging.WARNING, encoding="utf-8")
    except OSError:
        return


def _gravar_crash(texto):
    caminho = pasta_dados_usuario() / "erro.log"
    try:
        caminho.parent.mkdir(parents=True, exist_ok=True)
        with caminho.open("a", encoding="utf-8") as arquivo:
            arquivo.write(f"\n{datetime.now().isoformat()}\n{texto}\n")
    except OSError:
        return


def _mostrar_erro():
    try:
        pygame.display.init()
        tela = pygame.display.set_mode((520, 144))
        pygame.display.set_caption("Jogo UFRPE")
        fonte = pygame.font.Font(None, 25)
        tela.fill((32, 48, 72))
        linhas = (
            "O jogo encontrou um problema",
            "Consulte erro.log na pasta de dados do usuário",
            "Pressione uma tecla para fechar",
        )
        for indice, linha in enumerate(linhas):
            imagem = fonte.render(linha, False, (248, 248, 248))
            tela.blit(imagem, (18, 20 + indice * 34))
        pygame.display.flip()
        relogio = pygame.time.Clock()
        inicio = pygame.time.get_ticks()
        while pygame.time.get_ticks() - inicio < 12000:
            for evento in pygame.event.get():
                if evento.type in (pygame.QUIT, pygame.KEYDOWN):
                    return
            relogio.tick(30)
    except pygame.error:
        return
    finally:
        pygame.quit()


def main():
    empacotado = bool(getattr(sys, "frozen", False))
    if empacotado:
        _configurar_log()
    try:
        Jogo().rodar()
    except Exception:
        if not empacotado:
            raise
        texto = traceback.format_exc()
        _gravar_crash(texto)
        logging.getLogger("JogoUFRPE").exception("Falha inesperada no jogo")
        _mostrar_erro()


if __name__ == "__main__":
    main()
