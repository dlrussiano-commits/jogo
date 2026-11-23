   
                                                                        

                                                                                          
                                                                                      

              
                                                                                    
                                                                     

                                                                                        
                                          
   
import random

from config import CHANCE_ENCONTRO_PADRAO
from criaturas import Criatura

TABELAS_ENCONTRO = {
    "campus.tmj": {
        "chance": 12,
        "criaturas": [
            ("wurmple", 2, 4, 80),
            ("treecko", 3, 5, 20),
        ],
    },
    "praca_inicial.tmj": {
        "chance": 12,
        "criaturas": [
            ("wurmple", 2, 4, 80),
            ("treecko", 3, 5, 20),
        ],
            },
    "praca_dois_irmaos.tmj": {
        "chance": 12,
        "criaturas": [
            ("wurmple", 2, 4, 80),
            ("treecko", 3, 5, 20),
            ],
            },
}


def sortear_encontro(nome_mapa, sorteio=random):
       
                                                                                    
                                                    
                                                 
                                                                      
       
    tabela = TABELAS_ENCONTRO.get(nome_mapa)
    if tabela is None:
        return None
    chance = tabela.get("chance", CHANCE_ENCONTRO_PADRAO)
    if sorteio.randint(1, 100) > chance:
        return None
    opcoes = tabela["criaturas"]
    especie, nivel_min, nivel_max, _ = sorteio.choices(opcoes, weights=[o[3] for o in opcoes])[0]
    return Criatura(especie, sorteio.randint(nivel_min, nivel_max))
