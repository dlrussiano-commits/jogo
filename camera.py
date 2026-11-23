   
                                                    
   
from config import TILE, LARGURA_JOGO, ALTURA_JOGO


def _posicao_no_eixo(centro, tamanho_tela, tamanho_mapa):
       
                                         
                                                                                   
                                                                         
       
    if tamanho_mapa <= tamanho_tela:
        return -((tamanho_tela - tamanho_mapa) // 2)
    camera = centro - tamanho_tela // 2
    return max(0, min(camera, tamanho_mapa - tamanho_tela))


def calcular_camera(jogador, mapa):
    camera_x = _posicao_no_eixo(jogador.x + TILE // 2, LARGURA_JOGO, mapa.largura)
    camera_y = _posicao_no_eixo(jogador.y + TILE // 2, ALTURA_JOGO, mapa.altura)
    return camera_x, camera_y
