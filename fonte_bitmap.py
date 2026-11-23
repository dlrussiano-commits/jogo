   
                                                                                              

                                                                                           
                                                                                        
                                                 

                                                                                      
                                                                                     
   
import json
import unicodedata

import pygame


def _sem_acento(texto):
                                                                                            
    decomposto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c))


class FonteBitmap:
    def __init__(self, pasta):
        dados = json.loads((pasta / "fonte.json").read_text(encoding="utf-8"))
        atlas = pygame.image.load(pasta / "fonte_atlas.png").convert_alpha()
        self.altura = dados["altura"]
        self.espaco = dados["espaco"]                                           
        self.espacamento = dados["espacamento"]                                    
        self.letras = {}
        for letra, (inicio, largura) in dados["glifos"].items():
            self.letras[letra] = atlas.subsurface((inicio, 0, largura, self.altura))

    def _imagem_da_letra(self, letra):
        return self.letras.get(letra) or self.letras.get(_sem_acento(letra)) or self.letras.get("?")

    def largura(self, texto):
        total = 0
        for letra in texto:
            if letra == " ":
                total += self.espaco
            else:
                total += self._imagem_da_letra(letra).get_width() + self.espacamento
        return total

    def desenhar(self, tela, texto, x, y):
        for letra in texto:
            if letra == " ":
                x += self.espaco
                continue
            imagem = self._imagem_da_letra(letra)
            tela.blit(imagem, (x, y))
            x += imagem.get_width() + self.espacamento


class Digitos:
                                                                              
    def __init__(self, pasta):
        dados = json.loads((pasta / "digitos.json").read_text(encoding="utf-8"))
        folha = pygame.image.load(pasta / "digitos.png").convert_alpha()
        self.largura = dados["largura"]
        self.altura = dados["altura"]
        self.imagens = {
            digito: folha.subsurface((i * self.largura, 0, self.largura, self.altura))
            for i, digito in enumerate(dados["ordem"])
        }

    def desenhar(self, tela, numero, x, y, alinhar_direita=False):
                                                                                                        
        texto = str(numero)
        if alinhar_direita:
            x -= len(texto) * self.largura
        for digito in texto:
            tela.blit(self.imagens[digito], (x, y))
            x += self.largura
