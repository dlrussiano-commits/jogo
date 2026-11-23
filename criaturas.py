   
                                                                                   

                                              
                                                                                   
                                                                                          
                                                                                         

                                                                                
                                                
   
from dataclasses import dataclass


@dataclass(frozen=True)
class Golpe:
    nome: str
    tipo: str
    poder: int
    precisao: int
    pp: int                            
    prioridade: int = 0                                                                         
    gasta_pp: bool = True                                                             


GOLPES = {
    "pancada": Golpe("Pancada", "Normal", 40, 100, 35),
    "arranhao": Golpe("Arranhão", "Normal", 40, 100, 35),
    "absorver": Golpe("Absorver", "Planta", 20, 100, 25),
    "ataque_rapido": Golpe("Ataque Rápido", "Normal", 40, 100, 30, prioridade=1),
    "investida": Golpe("Investida", "Normal", 40, 95, 35),
    "ferrao": Golpe("Ferrão", "Veneno", 15, 100, 35),
    "debater": Golpe("Debater", "Normal", 50, 100, 1, gasta_pp=False),
}


@dataclass(frozen=True)
class Especie:
    id: str                                                                   
    nome: str
    tipos: tuple
    base: dict                                                               
    golpes: tuple                                       
    taxa_captura: int = 255                                                           


ESPECIES = {
    "treecko": Especie(
        "treecko", "Treecko", ("Planta",),
        {"hp": 40, "atq": 45, "def": 35, "atq_esp": 65, "def_esp": 55, "vel": 70},
        ("pancada", "arranhao", "absorver", "ataque_rapido"),
        taxa_captura=45,
    ),
    "wurmple": Especie(
        "wurmple", "Wurmple", ("Inseto",),
        {"hp": 45, "atq": 45, "def": 35, "atq_esp": 20, "def_esp": 30, "vel": 20},
        ("investida", "ferrao"),
        taxa_captura=255,
    ),
}


class SlotGolpe:
                                                                           
    def __init__(self, golpe):
        self.golpe = golpe
        self.pp = golpe.pp


class Criatura:
    def __init__(self, especie_id, nivel, progresso_exp=0.0):
                                                                              
        self.especie = ESPECIES[especie_id]
        self.nome = self.especie.nome
        self.nivel = nivel
        self.progresso_exp = progresso_exp

                                                                                 
        base = self.especie.base
        self.stats = {nome: 2 * valor * nivel // 100 + 5 for nome, valor in base.items()}
        self.hp_max = 2 * base["hp"] * nivel // 100 + nivel + 10
        self.stats["hp"] = self.hp_max
        self.hp = self.hp_max

        self.golpes = [SlotGolpe(GOLPES[g]) for g in self.especie.golpes[:4]]

    def curar(self):
                                                                        
        self.hp = self.hp_max
        for slot in self.golpes:
            slot.pp = slot.golpe.pp

    @property
    def viva(self):
        return self.hp > 0

    def receber_dano(self, dano):
        self.hp = max(0, self.hp - dano)




        