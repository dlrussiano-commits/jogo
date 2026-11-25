import pygame

from config import (
    TECLAS_AGIR, TECLAS_VOLTAR, LARGURA_JOGO, MENU_LARGURA, ALTURA_ITEM_MENU,
    COR_TEXTO, COR_CAIXA_FUNDO, COR_CAIXA_BORDA,
)
from interface.dialogo import CaixaDialogo
from mundo.estado_base import Estado
from salvamento import aplicar_save


TECLAS_ALTERAR_OPCAO = (
    pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d,
    pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s,
)


def _mover_indice(jogo, tecla, indice, quantidade):
    if tecla in (pygame.K_UP, pygame.K_w):
        jogo.audio.efeito("cursor")
        return (indice - 1) % quantidade
    if tecla in (pygame.K_DOWN, pygame.K_s):
        jogo.audio.efeito("cursor")
        return (indice + 1) % quantidade
    return None


class EstadoInicial(Estado):
    def __init__(self, jogo):
        super().__init__(jogo)
        self.transparente = False
        self.dados_save = self.jogo.save.carregar()
        if self.dados_save:
            self.opcoes = ["CONTINUAR", "NOVO JOGO", "APAGAR SAVE", "SAIR"]
        else:
            self.opcoes = ["NOVO JOGO", "SAIR"]
        self.indice = 0
        self.confirmando_novo = False
        self.confirmando_exclusao = False
        self.opcao_confirmacao = 0

    def _iniciar_novo(self):
        self.jogo.desempilhar()

    def _continuar(self):
        aplicar_save(self.jogo, self.dados_save)
        self.jogo.desempilhar()

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if self.confirmando_novo:
            self._tratar_confirmacao_novo(evento.key)
            return
        if self.confirmando_exclusao:
            self._tratar_confirmacao_exclusao(evento.key)
            return
        indice = _mover_indice(self.jogo, evento.key, self.indice, len(self.opcoes))
        if indice is not None:
            self.indice = indice
            return
        if evento.key in TECLAS_AGIR:
            self._selecionar_opcao()

    def _selecionar_opcao(self):
        self.jogo.audio.efeito("confirmar")
        opcao = self.opcoes[self.indice]
        if opcao == "CONTINUAR":
            self._continuar()
        elif opcao == "NOVO JOGO":
            if self.jogo.save.existe:
                self.confirmando_novo = True
                self.opcao_confirmacao = 1
            else:
                self._iniciar_novo()
        elif opcao == "APAGAR SAVE":
            self.confirmando_exclusao = True
            self.opcao_confirmacao = 1
        else:
            self.jogo.rodando = False

    def _apagar_save(self):
        self.jogo.save.excluir()
        self.dados_save = None
        self.opcoes = ["NOVO JOGO", "SAIR"]
        self.indice = 0

    def _tratar_confirmacao_novo(self, tecla):
        if tecla in TECLAS_VOLTAR:
            self.jogo.audio.efeito("voltar")
            self.confirmando_novo = False
        elif tecla in TECLAS_ALTERAR_OPCAO:
            self.opcao_confirmacao = 1 - self.opcao_confirmacao
        elif tecla in TECLAS_AGIR:
            self.jogo.audio.efeito("confirmar")
            if self.opcao_confirmacao == 0:
                self._iniciar_novo()
            self.confirmando_novo = False

    def _tratar_confirmacao_exclusao(self, tecla):
        if tecla in TECLAS_VOLTAR:
            self.jogo.audio.efeito("voltar")
            self.confirmando_exclusao = False
        elif tecla in TECLAS_ALTERAR_OPCAO:
            self.opcao_confirmacao = 1 - self.opcao_confirmacao
        elif tecla in TECLAS_AGIR:
            self.jogo.audio.efeito("confirmar")
            if self.opcao_confirmacao == 0:
                self._apagar_save()
            self.confirmando_exclusao = False

    def desenhar(self, tela):
        tela.fill((32, 48, 72))
        titulo = self.jogo.fonte.render("Jogo UFRPE", False, (248, 248, 248))
        tela.blit(titulo, (LARGURA_JOGO // 2 - titulo.get_width() // 2, 28))
        altura = len(self.opcoes) * 22 + 14
        caixa = pygame.Rect(56, 70, 144, altura)
        pygame.draw.rect(tela, COR_CAIXA_FUNDO, caixa)
        pygame.draw.rect(tela, COR_CAIXA_BORDA, caixa, 2)
        self._desenhar_opcoes(tela, caixa)
        if self.confirmando_novo:
            self._desenhar_confirmacao(tela, "Iniciar novo jogo?")
        if self.confirmando_exclusao:
            self._desenhar_confirmacao(tela, "Apagar o save?")

    def _desenhar_opcoes(self, tela, caixa):
        for indice, texto in enumerate(self.opcoes):
            x = caixa.x + 25
            y = caixa.y + 8 + indice * 22
            tela.blit(self.jogo.fonte.render(texto, False, COR_TEXTO), (x, y))
            if indice == self.indice:
                pygame.draw.polygon(tela, COR_CAIXA_BORDA, [(x - 12, y + 2), (x - 12, y + 10), (x - 7, y + 6)])

    def _desenhar_confirmacao(self, tela, pergunta):
        caixa = pygame.Rect(22, 112, 212, 48)
        pygame.draw.rect(tela, COR_CAIXA_FUNDO, caixa)
        pygame.draw.rect(tela, COR_CAIXA_BORDA, caixa, 2)
        tela.blit(self.jogo.fonte.render(pergunta, False, COR_TEXTO), (46, 119))
        for indice, texto in enumerate(("SIM", "NÃO")):
            x = 78 + indice * 66
            tela.blit(self.jogo.fonte.render(texto, False, COR_TEXTO), (x, 140))
            if indice == self.opcao_confirmacao:
                pygame.draw.polygon(tela, COR_CAIXA_BORDA, [(x - 11, 142), (x - 11, 150), (x - 6, 146)])


class EstadoMenu(Estado):
                                                                   
    transparente = True

    def __init__(self, jogo):
        super().__init__(jogo)
        self.caixa = CaixaDialogo(jogo.fonte)                                 
        self.confirmando_salvamento = False
        self.opcao_salvamento = 0
                                                                   
        self.opcoes = [
            ("EQUIPE", self._em_breve),
            ("MOCHILA", self._em_breve),
            ("SALVAR", self._pedir_salvamento),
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

    def _pedir_salvamento(self):
        self.confirmando_salvamento = True
        self.opcao_salvamento = 1

    def _salvar(self):
        try:
            self.jogo.save.salvar(self.jogo)
            self.jogo.audio.efeito("salvar")
            self.caixa.abrir(["Jogo salvo."])
        except OSError as erro:
            self.caixa.abrir([f"Não foi possível salvar o jogo: {erro}"])

    def _fechar(self):
        self.jogo.desempilhar()

    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if self.caixa.ativa:
            if evento.key in TECLAS_AGIR:
                self.caixa.avancar()
            return
        if self.confirmando_salvamento:
            self._tratar_confirmacao_salvamento(evento.key)
            return
        self._tratar_evento_menu(evento.key)

    def _tratar_evento_menu(self, tecla):
        if tecla in TECLAS_VOLTAR:
            self.jogo.audio.efeito("voltar")
            self._fechar()
            return
        indice = _mover_indice(self.jogo, tecla, self.indice, len(self.opcoes))
        if indice is not None:
            self.indice = indice
        elif tecla in TECLAS_AGIR:
            self.jogo.audio.efeito("confirmar")
            self.opcoes[self.indice][1]()

    def _tratar_confirmacao_salvamento(self, tecla):
        if tecla in TECLAS_VOLTAR:
            self.jogo.audio.efeito("voltar")
            self.confirmando_salvamento = False
        elif tecla in TECLAS_ALTERAR_OPCAO:
            self.opcao_salvamento = 1 - self.opcao_salvamento
        elif tecla in TECLAS_AGIR:
            self.jogo.audio.efeito("confirmar")
            self.confirmando_salvamento = False
            if self.opcao_salvamento == 0:
                self._salvar()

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
        if self.confirmando_salvamento:
            self._desenhar_confirmacao_salvamento(tela)

    def _desenhar_confirmacao_salvamento(self, tela):
        caixa = pygame.Rect(70, 92, 116, 46)
        pygame.draw.rect(tela, COR_CAIXA_FUNDO, caixa)
        pygame.draw.rect(tela, COR_CAIXA_BORDA, caixa, 2)
        tela.blit(self.jogo.fonte.render("Salvar jogo?", False, COR_TEXTO), (82, 98))
        for indice, texto in enumerate(("SIM", "NÃO")):
            x = 89 + indice * 48
            tela.blit(self.jogo.fonte.render(texto, False, COR_TEXTO), (x, 117))
            if indice == self.opcao_salvamento:
                pygame.draw.polygon(tela, COR_CAIXA_BORDA, [(x - 10, 119), (x - 10, 127), (x - 5, 123)])
