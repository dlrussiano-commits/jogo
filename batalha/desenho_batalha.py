import pygame

from config import (
    LARGURA_JOGO,
    ALTURA_JOGO,
    COR_PAINEL_BATALHA,
    MARGEM_TEXTO,
    ALTURA_LINHA,
    COR_TEXTO,
    COR_CAIXA_FUNDO,
    COR_CAIXA_BORDA,
    CAIXA,
    OPCOES_BATALHA,
    AREA_PAINEL_BATALHA,
    CAIXA_PERGUNTA_BATALHA,
    CAIXA_OPCOES_BATALHA,
    CAIXA_GOLPES_BATALHA,
    CAIXA_INFO_GOLPE_BATALHA,
    CAIXA_EQUIPE_BATALHA,
)
from dados import DADOS
from batalha.painel_batalha import (
    cor_hp,
    PLATAFORMA_INIMIGO,
    INIMIGO_CENTRO_X,
    INIMIGO_PES_Y,
    ALIADO_CENTRO_X,
    ALIADO_PES_Y,
)
from utilidades import quebrar_texto


def desenhar_batalha(batalha, tela):
    tela.blit(batalha.fundo, (0, 0))
    _desenhar_criaturas(batalha, tela)
    _desenhar_painel(batalha, tela)
    batalha.caixa.desenhar(tela)
    _desenhar_cortina(batalha, tela)


def _desenhar_criaturas(batalha, tela):
    if batalha.mostrar_inimigo or batalha.bola_visivel:
        x_plataforma, y_plataforma = PLATAFORMA_INIMIGO
        tela.blit(
            batalha.rec.plataforma,
            (x_plataforma + int(batalha.dx_inimigo), y_plataforma),
        )
    _desenhar_inimigo(batalha, tela)
    _desenhar_personagens_e_bola(batalha, tela)


def _desenhar_personagens_e_bola(batalha, tela):
    if batalha.mostrar_jogador:
        centro_x = ALIADO_CENTRO_X + int(batalha.dx_jogador)
        batalha.rec.jogador.desenhar(tela, 0, centro_x, ALIADO_PES_Y)
    if batalha.mostrar_aliado and batalha.piscando != "aliado":
        sprite = batalha.rec.sprite_criatura(batalha.aliado.especie.id, "costas")
        sprite.desenhar(
            tela,
            batalha._quadro("aliado"),
            ALIADO_CENTRO_X,
            ALIADO_PES_Y + int(batalha.dy_aliado),
        )
    if batalha.bola_visivel:
        x_bola = int(batalha.bola_x) + batalha.bola_giro - 6
        y_bola = int(batalha.bola_y) - 6
        tela.blit(batalha.rec.bola, (x_bola, y_bola))
    batalha.caixa_inimigo.desenhar(tela)
    batalha.caixa_aliado.desenhar(tela)


def _desenhar_inimigo(batalha, tela):
    if not batalha.mostrar_inimigo or batalha.piscando == "inimigo":
        return
    tela.set_clip(pygame.Rect(0, 0, LARGURA_JOGO, INIMIGO_PES_Y + 4))
    sprite = batalha.rec.sprite_criatura(batalha.inimigo.especie.id, "frente")
    sprite.desenhar(
        tela,
        batalha._quadro("inimigo"),
        INIMIGO_CENTRO_X + int(batalha.dx_inimigo),
        INIMIGO_PES_Y + int(batalha.dy_inimigo),
    )
    tela.set_clip(None)


def _desenhar_painel(batalha, tela):
    pygame.draw.rect(tela, COR_PAINEL_BATALHA, AREA_PAINEL_BATALHA)
    if batalha.fase == "menu":
        _desenhar_menu(batalha, tela)
        return
    if batalha.fase == "golpes":
        _desenhar_golpes(batalha, tela)
        return
    if batalha.fase == "mochila" or (batalha.fase == "roteiro" and batalha.depois == "mochila"):
        _desenhar_mochila(batalha, tela)
        return
    if batalha.fase == "equipe" or (batalha.fase == "roteiro" and batalha.depois == "equipe"):
        _desenhar_equipe(batalha, tela)


def _desenhar_cortina(batalha, tela):
    if batalha.cortina > 0:
        altura = int(batalha.cortina * ALTURA_JOGO / 2)
        tela.fill((0, 0, 0), (0, 0, LARGURA_JOGO, altura))
        tela.fill((0, 0, 0), (0, ALTURA_JOGO - altura, LARGURA_JOGO, altura))


def _caixa_branca(tela, retangulo):
    pygame.draw.rect(tela, COR_CAIXA_FUNDO, retangulo)
    pygame.draw.rect(tela, COR_CAIXA_BORDA, retangulo, 2)


def _texto(batalha, tela, texto, x, y, cor=COR_TEXTO):
    tela.blit(batalha.jogo.fonte.render(texto, False, cor), (x, y))


def _seta(tela, x, y):
    pygame.draw.polygon(tela, COR_CAIXA_BORDA, [(x, y), (x, y + 8), (x + 5, y + 4)])


def _desenhar_menu(batalha, tela):
    _caixa_branca(tela, CAIXA_PERGUNTA_BATALHA)
    largura = CAIXA_PERGUNTA_BATALHA.width - 2 * MARGEM_TEXTO
    linhas = quebrar_texto(f"O que {batalha.aliado.nome} vai fazer?", batalha.jogo.fonte, largura)
    for numero, linha in enumerate(linhas):
        _texto(batalha, tela, linha, CAIXA_PERGUNTA_BATALHA.x + MARGEM_TEXTO,
               CAIXA_PERGUNTA_BATALHA.y + 6 + numero * ALTURA_LINHA)
    _caixa_branca(tela, CAIXA_OPCOES_BATALHA)
    for numero, opcao in enumerate(OPCOES_BATALHA):
        x = CAIXA_OPCOES_BATALHA.x + 14 + (numero % 2) * 56
        y = CAIXA_OPCOES_BATALHA.y + 7 + (numero // 2) * 16
        _texto(batalha, tela, opcao, x, y)
        if numero == batalha.indice_opcao:
            _seta(tela, x - 9, y + 2)


def _desenhar_golpes(batalha, tela):
    _caixa_branca(tela, CAIXA_GOLPES_BATALHA)
    for numero, slot in enumerate(batalha.aliado.golpes):
        x = CAIXA_GOLPES_BATALHA.x + 14 + (numero % 2) * 70
        y = CAIXA_GOLPES_BATALHA.y + 7 + (numero // 2) * 16
        _texto(batalha, tela, slot.golpe.nome, x, y)
        if numero == batalha.indice_golpe:
            _seta(tela, x - 9, y + 2)
    slot = batalha.aliado.golpes[batalha.indice_golpe]
    _caixa_branca(tela, CAIXA_INFO_GOLPE_BATALHA)
    _texto(
            batalha, tela, f"PP {slot.pp}/{slot.golpe.pp}",
            CAIXA_INFO_GOLPE_BATALHA.x + 8, CAIXA_INFO_GOLPE_BATALHA.y + 7,
        )
    _texto(batalha, tela, slot.golpe.tipo.upper(), CAIXA_INFO_GOLPE_BATALHA.x + 8,
           CAIXA_INFO_GOLPE_BATALHA.y + 7 + ALTURA_LINHA + 2)


def _desenhar_mochila(batalha, tela):
    _caixa_branca(tela, CAIXA_EQUIPE_BATALHA)
    for numero, item_id in enumerate(batalha.itens):
        y = CAIXA_EQUIPE_BATALHA.y + 8 + numero * 16
        nome_item = DADOS.itens[item_id]["nome"]
        quantidade = batalha.jogo.mochila[item_id]
        _texto(batalha, tela, nome_item, CAIXA_EQUIPE_BATALHA.x + 20, y)
        _texto(batalha, tela, f"x{quantidade}", CAIXA_EQUIPE_BATALHA.x + 200, y)
        if numero == batalha.indice_item:
            _seta(tela, CAIXA_EQUIPE_BATALHA.x + 9, y + 2)
    _caixa_branca(tela, CAIXA)
    _texto(batalha, tela, "Z: usar    X: voltar", CAIXA.x + MARGEM_TEXTO, CAIXA.y + 6)


def _desenhar_equipe(batalha, tela):
    _caixa_branca(tela, CAIXA_EQUIPE_BATALHA)
    for numero, criatura in enumerate(batalha.jogo.equipe):
        _desenhar_linha_equipe(batalha, tela, numero, criatura)
    _caixa_branca(tela, CAIXA)
    if batalha.equipe_obrigatoria:
        pergunta = "Escolha a próxima criatura."
    else:
        pergunta = "Escolha uma criatura."
    _texto(batalha, tela, pergunta, CAIXA.x + MARGEM_TEXTO, CAIXA.y + 6)
    if not batalha.equipe_obrigatoria:
        _texto(batalha, tela, "Z: trocar    X: voltar", CAIXA.x + MARGEM_TEXTO,
               CAIXA.y + 6 + ALTURA_LINHA)


def _desenhar_linha_equipe(batalha, tela, numero, criatura):
    y = CAIXA_EQUIPE_BATALHA.y + 8 + numero * 20
    cor = COR_TEXTO if criatura.viva else (150, 150, 150)
    _texto(batalha, tela, criatura.nome, CAIXA_EQUIPE_BATALHA.x + 20, y, cor)
    _texto(batalha, tela, f"Lv{criatura.nivel}", CAIXA_EQUIPE_BATALHA.x + 90, y, cor)
    if criatura.viva:
        fracao_hp = criatura.hp / criatura.hp_max
        cores = cor_hp(batalha.rec.cores_hp, fracao_hp)
        barra = pygame.Rect(CAIXA_EQUIPE_BATALHA.x + 128, y + 3, 48, 5)
        pygame.draw.rect(tela, (73, 73, 73), barra.inflate(2, 2))
        tela.fill((227, 227, 227), barra)
        largura_cheia = max(1, int(48 * fracao_hp))
        tela.fill(cores["cheio"], (barra.x, barra.y, largura_cheia, barra.height))
        texto_hp = f"{criatura.hp}/{criatura.hp_max}"
        _texto(batalha, tela, texto_hp, CAIXA_EQUIPE_BATALHA.x + 184, y)
    else:
        _texto(batalha, tela, "DESMAIOU", CAIXA_EQUIPE_BATALHA.x + 128, y, cor)
    if numero == batalha.indice_equipe:
        _seta(tela, CAIXA_EQUIPE_BATALHA.x + 9, y + 2)
    if criatura is batalha.aliado and criatura.viva:
        _texto(batalha, tela, "*", CAIXA_EQUIPE_BATALHA.x + 222, y, cor)
