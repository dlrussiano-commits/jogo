   
                                                             

                                                                                     
                                                                                       
                                             

                                                                             
                                               
                                                                                       
                                                                        

                                                                    
   
import math
import random
from collections import namedtuple

from config import CHANCE_CRITICO

                                                                                   
                                                                                            
EFICACIA = {
    ("Planta", "Planta"): 0.5, ("Planta", "Inseto"): 0.5, ("Planta", "Veneno"): 0.5,
    ("Inseto", "Planta"): 2.0, ("Inseto", "Veneno"): 0.5,
    ("Veneno", "Planta"): 2.0, ("Veneno", "Veneno"): 0.5,
}

                                                                                      
TIPOS_ESPECIAIS = {"Planta", "Fogo", "Água", "Elétrico", "Gelo", "Psíquico", "Dragão", "Sombrio"}

ResultadoGolpe = namedtuple("ResultadoGolpe", "acertou dano eficacia critico")
ResultadoCaptura = namedtuple("ResultadoCaptura", "capturou sacudidas")


def eficacia(tipo_golpe, tipos_defensor):
                                                                                         
    multiplicador = 1.0
    for tipo in tipos_defensor:
        multiplicador *= EFICACIA.get((tipo_golpe, tipo), 1.0)
    return multiplicador


def tentar_golpe(atacante, defensor, golpe, sorteio=random):
       
                                  
                                                                    
                                           
                                                     
                                                                          
       
    if sorteio.randint(1, 100) > golpe.precisao:
        return ResultadoGolpe(False, 0, 1.0, False)

    if golpe.tipo in TIPOS_ESPECIAIS:
        ataque, defesa = atacante.stats["atq_esp"], defensor.stats["def_esp"]
    else:
        ataque, defesa = atacante.stats["atq"], defensor.stats["def"]

    base = (2 * atacante.nivel // 5 + 2) * golpe.poder * ataque // defesa // 50
    critico = sorteio.randint(1, CHANCE_CRITICO) == 1
    if critico:
        base *= 2
    base += 2

    efeito = eficacia(golpe.tipo, defensor.especie.tipos)
    multiplicador = efeito
    if golpe.tipo in atacante.especie.tipos:
        multiplicador *= 1.5
    multiplicador *= sorteio.randint(85, 100) / 100

    dano = 0 if efeito == 0 else max(1, int(base * multiplicador))
    return ResultadoGolpe(True, dano, efeito, critico)


def ordenar_acoes(acoes, sorteio=random):
       
                                                                                       
                                                                            
       
    return sorted(
        acoes,
        key=lambda a: (a[2].golpe.prioridade, a[1].stats["vel"], sorteio.random()),
        reverse=True,
    )


def valor_captura(criatura, bonus_bola=1.0):
       
                                                                          
                                                                                
                                                                                   
                                         
       
    hp_max = criatura.hp_max
    return (3 * hp_max - 2 * criatura.hp) * criatura.especie.taxa_captura * bonus_bola / (3 * hp_max)


def tentar_captura(criatura, bonus_bola=1.0, sorteio=random):
       
                                                                                      
                                           
                                               
                                                                                         
                                                                                   
       
    a = valor_captura(criatura, bonus_bola)
    if a >= 255:
        return ResultadoCaptura(True, 3)
    b = 1048560 / math.sqrt(math.sqrt(16711680 / a))
    passou = 0
    for _ in range(4):
        if sorteio.randint(0, 65535) >= b:
            break
        passou += 1
    return ResultadoCaptura(passou == 4, min(passou, 3))


def tentar_fuga(vel_aliado, vel_inimigo, tentativas, sorteio=random):
       
                                                                                              
                                                                                       
                                                                                         
                                                        
       
    if vel_aliado >= vel_inimigo:
        return True
    f = (vel_aliado * 128 // vel_inimigo + 30 * tentativas) % 256
    return sorteio.randint(0, 255) < f
