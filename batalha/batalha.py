
import math
import random

import pygame

from batalha.combate import tentar_golpe, ordenar_acoes, tentar_captura, tentar_fuga
from config import (
    TECLAS_AGIR, TECLAS_VOLTAR, FRAMES_MENSAGEM,
    FRAMES_ANIMACAO_CRIATURA, FRAMES_ENTRADA_CRIATURA, OPCOES_BATALHA,
    LIMITE_EQUIPE, FRAMES_ARREMESSO_BOLA, FRAMES_SACUDIDA_BOLA,
)
from dados import DADOS
from criaturas import GOLPES, SlotGolpe
from batalha.desenho_batalha import desenhar_batalha
from interface.dialogo import CaixaDialogo
from mundo.estado_base import Estado
from batalha.painel_batalha import (
    CaixaStatus, criar_fundo,
    INIMIGO_CENTRO_X, INIMIGO_PES_Y, ALIADO_CENTRO_X,
)

SETAS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}

def mover_cursor(indice, direcao, quantidade):

    linha, coluna = divmod(indice, 2)
    nova_linha = linha + direcao[1]
    nova_coluna = coluna + direcao[0]
    if not (0 <= nova_linha < 2 and 0 <= nova_coluna < 2):
        return indice
    novo = nova_linha * 2 + nova_coluna
    return novo if novo < quantidade else indice


CAIXA_EQUIPE = pygame.Rect(8, 6, 240, 134)                                          


class EstadoBatalha(Estado):
    def __init__(self, jogo, treinador=None, selvagem=None):
        super().__init__(jogo)
        self.rec = jogo.recursos_batalha
        self.treinador = treinador
        self.eh_selvagem = selvagem is not None
        jogo.audio.tocar_musica("batalha_selvagem" if self.eh_selvagem else "batalha_treinador", fade=500)
        self.aliado = next(c for c in jogo.equipe if c.viva)
        if self.eh_selvagem:
            self.inimigo = selvagem
        else:
            self.inimigo = next(c for c in treinador.equipe if c.viva)
        self.fundo = criar_fundo()
        self.caixa_aliado = CaixaStatus(self.rec, self.aliado, "aliado")
        self.caixa_inimigo = CaixaStatus(self.rec, self.inimigo, "inimigo")
        self.caixa = CaixaDialogo(jogo.fonte)
        self._inicializar_apresentacao()
        self._inicializar_captura()
        self._inicializar_opcoes()
        self._iniciar(self._roteiro_intro(), depois="menu")

    def _inicializar_apresentacao(self):
        self.mostrar_inimigo = False
        self.mostrar_jogador = False
        self.mostrar_aliado = False
        self.piscando = None
        self.dx_inimigo = 140
        self.dy_inimigo = 0
        self.dy_aliado = 0
        self.dx_jogador = -100
        self.cortina = 1.0
        self.anim = {"aliado": 0, "inimigo": 0}

    def _inicializar_captura(self):
        self.bola_visivel = False
        self.bola_x = 0
        self.bola_y = 0
        self.bola_giro = 0
        self.tentativas_fuga = 0
        self.itens = []
        self.indice_item = 0

    def _inicializar_opcoes(self):
        self.confirmou = False
        self.indice_opcao = 0
        self.indice_golpe = 0
        self.indice_equipe = 0
        self.equipe_obrigatoria = False
        self.roteiro = None
        self.depois = "menu"
        self.fase = "roteiro"

                                                                            
    def _caixa_de(self, lado):
        return self.caixa_aliado if lado == "aliado" else self.caixa_inimigo

    def _nome(self, lado):
                                                                                          
        if lado == "inimigo":
            sufixo = "selvagem" if self.eh_selvagem else "inimigo"
            return f"{self.inimigo.nome} {sufixo}"
        return self.aliado.nome

    def _quadro(self, lado):
                                                                                         
        restante = self.anim[lado]
        if restante <= 0:
            return 0                                           
        decorrido = FRAMES_ENTRADA_CRIATURA - restante
        return (decorrido // FRAMES_ANIMACAO_CRIATURA) % 2

    def _mostrar_aliado(self):
                                                                                              
        self.caixa_aliado = CaixaStatus(self.rec, self.aliado, "aliado")
        self.dy_aliado = 0
        self.mostrar_aliado = True
        self.caixa_aliado.entrar()
        self.anim["aliado"] = FRAMES_ENTRADA_CRIATURA
        self.indice_golpe = 0

                                                                               
    def _iniciar(self, roteiro, depois):
                                                                                         
        self.roteiro = roteiro
        self.depois = depois
        self.fase = "roteiro"
        self.confirmou = False

    def _esperar(self, quadros):
        for _ in range(quadros):
            yield

    def _animar(self, nome, de, para, quadros):
                                                                                      
        for i in range(1, quadros + 1):
            setattr(self, nome, de + (para - de) * i / quadros)
            yield

    def _mensagem(self, texto):
                                                                                           
        self.caixa.abrir([texto])
        self.confirmou = False
        espera = FRAMES_MENSAGEM
        while self.caixa.ativa:
            espera -= 1
            if self.confirmou or espera <= 0:
                self.caixa.avancar()                                                                
                self.confirmou = False
                espera = FRAMES_MENSAGEM
            yield

    def _roteiro_mensagens(self, textos):
        for texto in textos:
            yield from self._mensagem(texto)

    def _piscar(self, lado):
        for i in range(18):
            self.piscando = lado if (i // 3) % 2 == 0 else None
            yield
        self.piscando = None

    def _enviar_inimigo(self, criatura):
                                                                                                    
        self.inimigo = criatura
        self.caixa_inimigo = CaixaStatus(self.rec, criatura, "inimigo")
        self.dy_inimigo = 0
        self.dx_inimigo = 140
        self.mostrar_inimigo = True
        self.anim["inimigo"] = FRAMES_ENTRADA_CRIATURA
        yield from self._animar("dx_inimigo", 140, 0, 30)
        self.caixa_inimigo.entrar()
        if self.eh_selvagem:
            yield from self._mensagem(f"Um {criatura.nome} selvagem apareceu!")
        else:
            yield from self._mensagem(f"{self.treinador.nome} enviou {criatura.nome}!")

    def _roteiro_intro(self):
        yield from self._animar("cortina", 1.0, 0.0, 20)
        yield from self._enviar_inimigo(self.inimigo)

        self.mostrar_jogador = True
        yield from self._animar("dx_jogador", -100, 0, 20)
        yield from self._mensagem(f"Vai, {self.aliado.nome}!")
        yield from self._animar("dx_jogador", 0, -100, 20)
        self.mostrar_jogador = False
        self._mostrar_aliado()
        yield from self._esperar(20)

    def _roteiro_trocar(self, indice, voluntaria):
  
        if voluntaria:
            yield from self._mensagem(f"Volte, {self.aliado.nome}!")
            yield from self._animar("dy_aliado", 0, 60, 15)
        self.mostrar_aliado = False
        self.caixa_aliado.visivel = False
        self.aliado = self.jogo.equipe[indice]
        yield from self._mensagem(f"Vai, {self.aliado.nome}!")
        self._mostrar_aliado()
        yield from self._esperar(20)

                                                                              
    def _escolher_golpe_inimigo(self):
                                                                  
        disponiveis = [slot for slot in self.inimigo.golpes if slot.pp > 0]
        if disponiveis:
            return random.choice(disponiveis)
        return SlotGolpe(GOLPES["debater"])

    def _roteiro_turno(self, escolha):

        acoes = []
        if escolha[0] == "trocar":
            yield from self._roteiro_trocar(escolha[1], voluntaria=True)
        elif escolha[0] == "golpe":
            acoes.append(("aliado", self.aliado, escolha[1]))
        acoes.append(("inimigo", self.inimigo, self._escolher_golpe_inimigo()))

        for lado, atacante, slot in ordenar_acoes(acoes):
            if not atacante.viva:
                continue
            yield from self._executar_golpe(lado, atacante, slot)
            alvo = "inimigo" if lado == "aliado" else "aliado"
            criatura_alvo = self.inimigo if alvo == "inimigo" else self.aliado
            if not criatura_alvo.viva:
                yield from self._tratar_desmaio(alvo)
                return

    def _executar_golpe(self, lado, atacante, slot):
        golpe = slot.golpe
        alvo = "inimigo" if lado == "aliado" else "aliado"
        defensor = self.inimigo if alvo == "inimigo" else self.aliado

        if golpe.gasta_pp:
            slot.pp -= 1
        yield from self._mensagem(f"{self._nome(lado)} usou {golpe.nome}!")

        resultado = tentar_golpe(atacante, defensor, golpe)
        if not resultado.acertou:
            yield from self._mensagem(f"O ataque de {self._nome(lado)} errou!")
            return

        yield from self._piscar(alvo)
        defensor.receber_dano(resultado.dano)
        self._tocar_som_golpe(resultado)
        while self._caixa_de(alvo).animando:
            yield
        yield from self._esperar(15)
        yield from self._mostrar_efeitos_golpe(resultado)

    def _tocar_som_golpe(self, resultado):
        if resultado.eficacia > 1:
            self.jogo.audio.efeito("golpe_super_efetivo")
        elif resultado.eficacia < 1:
            self.jogo.audio.efeito("golpe_pouco_efetivo")
        else:
            self.jogo.audio.efeito("golpe")

    def _mostrar_efeitos_golpe(self, resultado):
        if resultado.critico:
            yield from self._mensagem("Acertou um golpe crítico!")
        if resultado.eficacia > 1:
            yield from self._mensagem("Foi super efetivo!")
        elif resultado.eficacia < 1:
            yield from self._mensagem("Não foi muito efetivo...")

    def _tratar_desmaio(self, lado):
        self.jogo.audio.efeito("desmaio")
        if lado == "inimigo":
            yield from self._tratar_desmaio_inimigo()
            return
        yield from self._tratar_desmaio_aliado()

    def _tratar_desmaio_inimigo(self):
        yield from self._animar("dy_inimigo", 0, 50, 25)
        self.mostrar_inimigo = False
        self.caixa_inimigo.visivel = False
        yield from self._mensagem(f"{self._nome('inimigo')} desmaiou!")
        if self.eh_selvagem:
            yield from self._roteiro_sair()
            return
        proximos = [criatura for criatura in self.treinador.equipe if criatura.viva]
        if proximos:
            yield from self._enviar_inimigo(proximos[0])
        else:
            yield from self._roteiro_vitoria()

    def _tratar_desmaio_aliado(self):
        yield from self._animar("dy_aliado", 0, 60, 25)
        self.mostrar_aliado = False
        self.caixa_aliado.visivel = False
        yield from self._mensagem(f"{self.aliado.nome} desmaiou!")
        for indice, criatura in enumerate(self.jogo.equipe):
            if criatura.viva:
                self.equipe_obrigatoria = True
                self.indice_equipe = indice
                self.depois = "equipe"
                return
        yield from self._roteiro_derrota()

    def _roteiro_vitoria(self):
        self.jogo.audio.efeito("vitoria")
        yield from self._mensagem(f"Você derrotou {self.treinador.nome}!")
        yield from self._roteiro_mensagens(self.treinador.falas_derrota)
        self.jogo.mundo.registrar_derrotado(self.treinador.id)
        yield from self._animar("cortina", 0.0, 1.0, 20)
        self._restaurar_musica_mapa()
        self.jogo.desempilhar()                                               

    def _roteiro_derrota(self):

        yield from self._mensagem("Você não tem mais criaturas em condições de lutar!")
        yield from self._mensagem("Tudo escureceu à sua frente...")
        yield from self._animar("cortina", 0.0, 1.0, 20)
        for criatura in self.jogo.equipe:
            criatura.curar()
        if self.treinador is not None:                                                      
            for criatura in self.treinador.equipe:
                criatura.curar()
            self.treinador.voltar_ao_posto()
        inicio = DADOS.inicio
        self.jogo.mundo.trocar(inicio["mapa"])
        self.jogo.jogador.mapa = self.jogo.mundo.mapa
        self.jogo.jogador.teletransportar(*inicio["tile"], inicio["olhando"])
        self._restaurar_musica_mapa()
        self.jogo.desempilhar()

    def _roteiro_sem_pp(self):
                                                                               
        yield from self._mensagem(f"{self.aliado.nome} não tem mais golpes!")
        yield from self._roteiro_turno(("golpe", SlotGolpe(GOLPES["debater"])))

                                                                                               
    def _roteiro_sair(self):
                                                                                               
        yield from self._animar("cortina", 0.0, 1.0, 20)
        self._restaurar_musica_mapa()
        self.jogo.desempilhar()

    def _restaurar_musica_mapa(self):
        self.jogo.audio.tocar_musica(f"mapa:{self.jogo.mundo.mapa.nome}", fade=500)

    def _roteiro_fugir(self):
 
        self.tentativas_fuga += 1
        if tentar_fuga(self.aliado.stats["vel"], self.inimigo.stats["vel"], self.tentativas_fuga):
            yield from self._mensagem("Você fugiu em segurança!")
            yield from self._roteiro_sair()
        else:
            yield from self._mensagem("Não deu para fugir!")
            yield from self._roteiro_turno(("nada",))

    def _balancar_bola(self):
                                                                                           
        quadros = 16
        for i in range(1, quadros + 1):
            self.bola_giro = round(3 * math.sin(i / quadros * 4 * math.pi))
            yield
        self.bola_giro = 0

    def _guardar_captura(self, criatura):
        self.jogo.flags_captura[criatura.especie.id] = True
                                                                                             
        if len(self.jogo.equipe) < LIMITE_EQUIPE:
            self.jogo.equipe.append(criatura)
            return None
        self.jogo.caixa.append(criatura)
        return f"{criatura.nome} foi enviado para a caixa."

    def _roteiro_capturar(self, item_id):

        item = DADOS.itens[item_id]
        self.jogo.mochila[item_id] -= 1
        yield from self._mensagem(f"Você usou {item['nome']}!")
        resultado = tentar_captura(self.inimigo, item["bonus"])
        yield from self._roteiro_arremessar_bola()
        for _ in range(resultado.sacudidas):
            yield from self._esperar(FRAMES_SACUDIDA_BOLA)
            yield from self._balancar_bola()
        yield from self._esperar(FRAMES_SACUDIDA_BOLA)
        if resultado.capturou:
            yield from self._roteiro_captura_confirmada()
            return
        yield from self._roteiro_criatura_escapou(resultado.sacudidas)

    def _roteiro_arremessar_bola(self):
        x0, y0 = ALIADO_CENTRO_X, 110
        x1, y1 = INIMIGO_CENTRO_X, INIMIGO_PES_Y - 24
        self.bola_visivel = True
        for i in range(1, FRAMES_ARREMESSO_BOLA + 1):
            t = i / FRAMES_ARREMESSO_BOLA
            self.bola_x = x0 + (x1 - x0) * t
            self.bola_y = y0 + (y1 - y0) * t - 4 * 36 * t * (1 - t)
            yield

                                                           
        self.mostrar_inimigo = False
        yield from self._esperar(10)
        yield from self._animar("bola_y", y1, INIMIGO_PES_Y - 6, 14)

    def _roteiro_captura_confirmada(self):
        self.jogo.audio.efeito("captura")
        yield from self._mensagem(f"Pegou! {self.inimigo.nome} foi capturado!")
        aviso = self._guardar_captura(self.inimigo)
        if aviso:
            yield from self._mensagem(aviso)
        yield from self._roteiro_sair()

    def _roteiro_criatura_escapou(self, sacudidas):
        self.bola_visivel = False
        self.mostrar_inimigo = True
        self.anim["inimigo"] = FRAMES_ENTRADA_CRIATURA
        escapes = [
            "Ah, não! A criatura escapou!",
            "Aff! Achei que tinha pegado!",
            "Aargh! Quase!",
            "Droga! Estava tão perto!",
        ]
        yield from self._mensagem(escapes[sacudidas])
        yield from self._roteiro_turno(("nada",))

                                                                               
    def tratar_evento(self, evento):
        if evento.type != pygame.KEYDOWN:
            return
        if evento.key in SETAS:
            self.jogo.audio.efeito("cursor")
        elif evento.key in TECLAS_AGIR:
            self.jogo.audio.efeito("confirmar")
        elif evento.key in TECLAS_VOLTAR:
            self.jogo.audio.efeito("voltar")
        if self.fase == "roteiro":
            if evento.key in TECLAS_AGIR:
                self.confirmou = True
        elif self.fase == "menu":
            self._evento_menu(evento.key)
        elif self.fase == "golpes":
            self._evento_golpes(evento.key)
        elif self.fase == "equipe":
            self._evento_equipe(evento.key)
        elif self.fase == "mochila":
            self._evento_mochila(evento.key)

    def _evento_menu(self, tecla):
        if tecla in SETAS:
            self.indice_opcao = mover_cursor(self.indice_opcao, SETAS[tecla], len(OPCOES_BATALHA))
            return
        if tecla not in TECLAS_AGIR:
            return
        opcao = OPCOES_BATALHA[self.indice_opcao]
        if opcao == "LUTAR":
            self._escolher_lutar()
        elif opcao == "EQUIPE":
            self._abrir_equipe()
        elif opcao == "MOCHILA":
            self._abrir_mochila()
        elif opcao == "FUGIR":
            self._fugir()

    def _escolher_lutar(self):
        for golpe in self.aliado.golpes:
            if golpe.pp > 0:
                self.fase = "golpes"
                return
        self._iniciar(self._roteiro_sem_pp(), depois="menu")

    def _abrir_equipe(self):
        self.equipe_obrigatoria = False
        self.indice_equipe = self.jogo.equipe.index(self.aliado)
        self.fase = "equipe"

    def _abrir_mochila(self):
        self.itens = [item for item, quantidade in self.jogo.mochila.items() if quantidade > 0]
        if not self.itens:
            self._iniciar(self._roteiro_mensagens(["Sua mochila está vazia!"]), depois="menu")
            return
        self.indice_item = 0
        self.fase = "mochila"

    def _fugir(self):
        if self.eh_selvagem:
            self._iniciar(self._roteiro_fugir(), depois="menu")
            return
        aviso = ["Não dá para fugir de uma batalha de treinador!"]
        self._iniciar(self._roteiro_mensagens(aviso), depois="menu")

    def _evento_mochila(self, tecla):
                                                                                                   
        if tecla in SETAS:
            self.indice_item = (self.indice_item + SETAS[tecla][1]) % len(self.itens)
        elif tecla in TECLAS_VOLTAR:
            self.fase = "menu"
        elif tecla in TECLAS_AGIR:
            if not self.eh_selvagem:
                aviso = ["Não dá para capturar a criatura de outro treinador!"]
                self._iniciar(self._roteiro_mensagens(aviso), depois="mochila")
            else:
                self._iniciar(self._roteiro_capturar(self.itens[self.indice_item]), depois="menu")

    def _evento_golpes(self, tecla):
        if tecla in SETAS:
            self.indice_golpe = mover_cursor(self.indice_golpe, SETAS[tecla], len(self.aliado.golpes))
        elif tecla in TECLAS_VOLTAR:
            self.fase = "menu"
        elif tecla in TECLAS_AGIR:
            slot = self.aliado.golpes[self.indice_golpe]
            if slot.pp <= 0:
                aviso = ["Não resta PP para este golpe!"]
                self._iniciar(self._roteiro_mensagens(aviso), depois="golpes")
            else:
                self._iniciar(self._roteiro_turno(("golpe", slot)), depois="menu")

    def _evento_equipe(self, tecla):
        equipe = self.jogo.equipe
        if tecla in SETAS:
            self.indice_equipe = (self.indice_equipe + SETAS[tecla][1]) % len(equipe)
        elif tecla in TECLAS_VOLTAR:
            if not self.equipe_obrigatoria:                                                       
                self.fase = "menu"
        elif tecla in TECLAS_AGIR:
            escolhida = equipe[self.indice_equipe]
            if not escolhida.viva:
                aviso = [f"{escolhida.nome} não tem forças para lutar!"]
                self._iniciar(self._roteiro_mensagens(aviso), depois="equipe")
            elif escolhida is self.aliado:
                aviso = [f"{escolhida.nome} já está em batalha!"]
                self._iniciar(self._roteiro_mensagens(aviso), depois="equipe")
            elif self.equipe_obrigatoria:
                                                                     
                self.equipe_obrigatoria = False
                self._iniciar(self._roteiro_trocar(self.indice_equipe, voluntaria=False), depois="menu")
            else:
                self._iniciar(self._roteiro_turno(("trocar", self.indice_equipe)), depois="menu")

                                                                             
    def atualizar(self):
        for lado in self.anim:
            if self.anim[lado] > 0:
                self.anim[lado] -= 1
        self.caixa_aliado.atualizar()
        self.caixa_inimigo.atualizar()
        if self.fase == "roteiro":
            try:
                next(self.roteiro)
            except StopIteration:                                    
                self.fase = self.depois

                                                                              
    def desenhar(self, tela):
        desenhar_batalha(self, tela)
