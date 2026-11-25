
import json
from collections import namedtuple

import pygame

from config import (
    TILE, MASCARA_GID,
    CAMADA_CHAO, CAMADA_OBJETOS, CAMADA_COPAS, CAMADA_COLISAO, CAMADA_PORTAS, CAMADA_ENCONTROS,
    CIMA, BAIXO, ESQUERDA, DIREITA,
)

                                                                    
Porta = namedtuple("Porta", "destino x y olhando")

DIRECOES_TEXTO = {"cima": CIMA, "baixo": BAIXO, "esquerda": ESQUERDA, "direita": DIREITA}


class Tileset:

    def __init__(self, dados, pasta):
        self.primeiro_gid = dados["firstgid"]
        self.colunas = dados["columns"]
        self.quantidade = dados["tilecount"]
                                                                          
        caminho_imagem = (pasta / dados["image"]).resolve()
        self.imagem = pygame.image.load(caminho_imagem).convert_alpha()

    def tem(self, gid):
        return self.primeiro_gid <= gid < self.primeiro_gid + self.quantidade

    def recortar(self, gid):
        indice = gid - self.primeiro_gid
        coluna = indice % self.colunas
        linha = indice // self.colunas
        return self.imagem.subsurface((coluna * TILE, linha * TILE, TILE, TILE))


def carregar_tileset(referencia, pasta_do_mapa):

    primeiro_gid = referencia["firstgid"]
    if "source" in referencia:
        caminho = pasta_do_mapa / referencia["source"]
        if caminho.suffix != ".tsj":
            raise ValueError(
                f"Tileset externo '{caminho.name}' não está em JSON. No Tiled, "
                "marque 'Embed in map' ao criar o tileset, ou exporte-o como .tsj."
            )
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        pasta = caminho.parent
    else:
        dados = referencia
        pasta = pasta_do_mapa
    dados = dict(dados, firstgid=primeiro_gid)
    return Tileset(dados, pasta)


class Mapa:
    def __init__(self, caminho):
        pasta = caminho.parent
        self.nome = caminho.name                               
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        self._definir_tamanho(dados)

        self.tilesets = [carregar_tileset(ref, pasta) for ref in dados["tilesets"]]

                                                                                  
        destinos = self._criar_superficies()

        self._criar_camadas_vazias()

        self._carregar_camadas(dados["layers"], destinos)

        self.grade = self._criar_grade()

    def _definir_tamanho(self, dados):
        self.colunas = dados["width"]
        self.linhas = dados["height"]
        self.largura = self.colunas * TILE
        self.altura = self.linhas * TILE

    def _criar_camadas_vazias(self):
        self.paredes = set()
        self.tiles_ocupados = set()
        self.portas = {}
        self.encontros = set()
        self.spawn_inicial = None

    def _criar_superficies(self):
        self.chao = pygame.Surface((self.largura, self.altura))
        self.objetos = pygame.Surface((self.largura, self.altura), pygame.SRCALPHA)
        self.copas = pygame.Surface((self.largura, self.altura), pygame.SRCALPHA)
        return {
            CAMADA_CHAO: self.chao,
            CAMADA_OBJETOS: self.objetos,
            CAMADA_COPAS: self.copas,
        }

    def _carregar_camadas(self, camadas, destinos):
        for camada in camadas:
            nome = camada["name"]
            if camada["type"] == "objectgroup":
                self._ler_spawn_inicial(camada)
                if nome == CAMADA_PORTAS:
                    self._ler_portas(camada)
            elif camada["type"] == "tilelayer":
                if nome == CAMADA_COLISAO:
                    self._ler_colisao(camada)
                elif nome == CAMADA_ENCONTROS:
                    self._ler_encontros(camada)
                elif nome in destinos and camada.get("visible", True):
                    self._pintar_camada(camada, destinos[nome])

    def _ler_spawn_inicial(self, camada):
        for objeto in camada["objects"]:
            if objeto.get("name") != "spawn_inicial":
                continue

            propriedades = {
                propriedade["name"]: propriedade["value"]
                for propriedade in objeto.get("properties", [])
            }
            direcao_texto = str(propriedades["direcao"]).strip().lower()
            if direcao_texto not in DIRECOES_TEXTO:
                raise ValueError(
                    "'direcao' do spawn_inicial deve ser cima, baixo, esquerda ou direita."
                )
            self.spawn_inicial = (
                int(objeto["x"] // TILE),
                int(objeto["y"] // TILE),
                DIRECOES_TEXTO[direcao_texto],
            )
            return

    def _achar_tile(self, gid):
                                                                                
        for tileset in self.tilesets:
            if tileset.tem(gid):
                return tileset.recortar(gid)
        raise ValueError(f"Nenhum tileset tem o tile {gid}.")

    def _percorrer(self, camada):

        for i, gid in enumerate(camada["data"]):
            gid = gid & MASCARA_GID
            if gid != 0:
                yield i % self.colunas, i // self.colunas, gid

    def _pintar_camada(self, camada, superficie):
        for tile_x, tile_y, gid in self._percorrer(camada):
            superficie.blit(self._achar_tile(gid), (tile_x * TILE, tile_y * TILE))

    def _ler_colisao(self, camada):
        for tile_x, tile_y, _ in self._percorrer(camada):
            self.paredes.add((tile_x, tile_y))

    def _ler_encontros(self, camada):
                                                                                                     
        for tile_x, tile_y, _ in self._percorrer(camada):
            self.encontros.add((tile_x, tile_y))

    def _ler_portas(self, camada):
                                                   
        for obj in camada["objects"]:
            self._ler_porta(obj)

    def _ler_porta(self, objeto):
        props = {p["name"]: p["value"] for p in objeto.get("properties", [])}
        faltando = [n for n in ("destino", "destino_x", "destino_y") if n not in props]
        if faltando:
            raise ValueError(
                f"Porta em ({objeto['x']:.0f}, {objeto['y']:.0f}) do mapa '{self.nome}' "
                f"sem as propriedades: {', '.join(faltando)}."
            )
        olhando = None
        if "olhando" in props:
            texto = str(props["olhando"]).strip().lower()
            if texto not in DIRECOES_TEXTO:
                raise ValueError(f"'olhando' deve ser cima, baixo, esquerda ou direita (veio '{texto}').")
            olhando = DIRECOES_TEXTO[texto]
        porta = Porta(props["destino"], int(props["destino_x"]), int(props["destino_y"]), olhando)
        largura = max(objeto.get("width", 0), 1)
        altura = max(objeto.get("height", 0), 1)
        tile_x0 = int(objeto["x"] // TILE)
        tile_y0 = int(objeto["y"] // TILE)
        tile_x1 = int((objeto["x"] + largura - 1) // TILE)
        tile_y1 = int((objeto["y"] + altura - 1) // TILE)
        for tile_y in range(tile_y0, tile_y1 + 1):
            for tile_x in range(tile_x0, tile_x1 + 1):
                self.portas[(tile_x, tile_y)] = porta

    def _criar_grade(self):
                                                                                                  
        grade = pygame.Surface((self.largura, self.altura), pygame.SRCALPHA)
        for tile_x, tile_y in self.encontros:
            grade.fill((0, 220, 0, 80), (tile_x * TILE, tile_y * TILE, TILE, TILE))
        for tile_x, tile_y in self.paredes:
            grade.fill((255, 0, 0, 80), (tile_x * TILE, tile_y * TILE, TILE, TILE))
        cor = (255, 255, 255)
        for x in range(0, self.largura, TILE):
            pygame.draw.line(grade, cor, (x, 0), (x, self.altura - 1))
        for y in range(0, self.altura, TILE):
            pygame.draw.line(grade, cor, (0, y), (self.largura - 1, y))
        return grade

    def bloquear(self, tile_x, tile_y):
                                                              
        self.tiles_ocupados.add((tile_x, tile_y))

    def desbloquear(self, tile_x, tile_y):
                                                                                    
        self.tiles_ocupados.discard((tile_x, tile_y))

    def eh_livre(self, tile_x, tile_y):
        fora_do_mapa = not (0 <= tile_x < self.colunas and 0 <= tile_y < self.linhas)
        if fora_do_mapa:
            return False
        if (tile_x, tile_y) in self.paredes:                                                   
            return False
        return (tile_x, tile_y) not in self.tiles_ocupados

    def desenhar_base(self, tela, camera_x, camera_y, com_grade):

        tela.fill((0, 0, 0))
        posicao = (-camera_x, -camera_y)
        tela.blit(self.chao, posicao)
        tela.blit(self.objetos, posicao)
        if com_grade:
            tela.blit(self.grade, posicao)

    def desenhar_copas(self, tela, camera_x, camera_y):
                                                        
        tela.blit(self.copas, (-camera_x, -camera_y))
