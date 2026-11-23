   
                                                 
                                                                 
                                                                       
                                                             
   
from pathlib import Path

import pygame

      
LARGURA_JOGO = 256
ALTURA_JOGO = 192
ESCALA = 4
TILE = 16
FPS = 60
VELOCIDADE = 2                                                                  

                                                          
PASTA_RAIZ = Path(__file__).parent
PASTA_ASSETS = PASTA_RAIZ / "assets"
PASTA_MAPAS = PASTA_RAIZ / "mapas"
MAPA_INICIAL = "campus.tmj"

                                                   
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
TILE_INICIAL = (16, 12)                                                                      
FRAMES_BARRA_HP = 90                                                                  
COR_PAINEL_BATALHA = (48, 56, 88)
OPCOES_BATALHA = ("LUTAR", "MOCHILA", "EQUIPE", "FUGIR")

                                                          
CHANCE_ENCONTRO_PADRAO = 10                                                                   
LIMITE_EQUIPE = 6                                                                      
FRAMES_ARREMESSO_BOLA = 30                                                         
FRAMES_SACUDIDA_BOLA = 40                                         
                                                                                            
ITENS = {
    "bola": {"nome": "Bola", "bonus": 1.0},
}
MOCHILA_INICIAL = {"bola": 10}                            

                  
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
