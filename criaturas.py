
from dados import DADOS, Especie, Golpe


GOLPES = DADOS.golpes
ESPECIES = DADOS.especies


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



