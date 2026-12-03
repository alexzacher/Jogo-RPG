from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import random


@dataclass(frozen=True)
class AcaoResultado:
    """Representa o resultado imutável de uma ação em combate (Domínio -> UI)."""

    tipo: str  # "ataque", "defesa", "cura", "invalido"
    ator: str
    alvo: str
    golpe: str
    valor: int
    dano_base: int
    vida_alvo: int
    bloqueado: bool = False
    mensagem: str = ""


class Personagem(ABC):
    """Classe base abstrata para todos os personagens do RPG."""

    def __init__(self, nome: str, vida_maxima: int = 100) -> None:
        self._nome = nome
        self._vida_maxima = max(1, vida_maxima)
        self._vida = self._vida_maxima
        self._defendendo = False
        self._golpes: list[str] = []

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def vida(self) -> int:
        return self._vida

    @property
    def vida_maxima(self) -> int:
        return self._vida_maxima

    @property
    def esta_vivo(self) -> bool:
        return self._vida > 0

    @property
    def defendendo(self) -> bool:
        return self._defendendo

    @property
    def golpes(self) -> tuple[str, ...]:
        return tuple(self._golpes)

    @property
    def classe_nome(self) -> str:
        return type(self).__name__

    def atacar(self, alvo: Personagem, dano_max: int = 35) -> AcaoResultado:
        """Executa um ataque aleatório contra o alvo e retorna o resultado."""
        if not self.esta_vivo:
            return AcaoResultado(
                tipo="invalido",
                ator=self._nome,
                alvo=alvo.nome,
                golpe="-",
                valor=0,
                dano_base=0,
                vida_alvo=alvo.vida,
                mensagem=f"{self._nome} já está derrotado e não pode atacar.",
            )
        if not alvo.esta_vivo:
            return AcaoResultado(
                tipo="invalido",
                ator=self._nome,
                alvo=alvo.nome,
                golpe="-",
                valor=0,
                dano_base=0,
                vida_alvo=alvo.vida,
                mensagem=f"{alvo.nome} já foi derrotado.",
            )

        self._defendendo = False
        golpe = random.choice(self._golpes) if self._golpes else "Ataque básico"
        dano_sofrido, bloqueado = alvo.receber_dano(dano_max)

        detalhe_defesa = " (defendido!)" if bloqueado else ""
        if not alvo.esta_vivo:
            msg = f"{self._nome} usou {golpe} ({dano_sofrido} de dano{detalhe_defesa}) e derrotou {alvo.nome}!"
        else:
            msg = f"{self._nome} usou {golpe} em {alvo.nome}: {dano_sofrido} de dano{detalhe_defesa}."

        return AcaoResultado(
            tipo="ataque",
            ator=self._nome,
            alvo=alvo.nome,
            golpe=golpe,
            valor=dano_sofrido,
            dano_base=dano_max,
            vida_alvo=alvo.vida,
            bloqueado=bloqueado,
            mensagem=msg,
        )

    def defender(self) -> AcaoResultado:
        """Assume postura defensiva para reduzir o próximo dano recebido."""
        if not self.esta_vivo:
            return AcaoResultado(
                tipo="invalido",
                ator=self._nome,
                alvo=self._nome,
                golpe="Defesa",
                valor=0,
                dano_base=0,
                vida_alvo=self._vida,
                mensagem=f"{self._nome} já está derrotado e não pode defender.",
            )

        self._defendendo = True
        return AcaoResultado(
            tipo="defesa",
            ator=self._nome,
            alvo=self._nome,
            golpe="Postura Defensiva",
            valor=0,
            dano_base=0,
            vida_alvo=self._vida,
            mensagem=f"{self._nome} ergueu a guarda e reduzirá o próximo ataque!",
        )

    def receber_dano(self, dano_max: int) -> tuple[int, bool]:
        """Calcula e aplica dano ao personagem, considerando postura defensiva."""
        dano_rolado = random.randint(1, max(1, dano_max))
        bloqueado = self._defendendo
        if bloqueado:
            dano_final = max(1, dano_rolado // 2)
            self._defendendo = False
        else:
            dano_final = dano_rolado

        self._vida = max(0, self._vida - dano_final)
        return dano_final, bloqueado

    def _aplicar_cura(self, cura_max: int, nome_habilidade: str) -> AcaoResultado:
        """Helper compartilhado entre subclasses para aplicar cura respeitando vida máxima."""
        if not self.esta_vivo:
            return AcaoResultado(
                tipo="invalido",
                ator=self._nome,
                alvo=self._nome,
                golpe=nome_habilidade,
                valor=0,
                dano_base=0,
                vida_alvo=self._vida,
                mensagem=f"{self._nome} não pode se curar pois está derrotado.",
            )

        self._defendendo = False
        cura_rolada = random.randint(1, max(1, cura_max))
        vida_anterior = self._vida
        self._vida = min(self._vida_maxima, self._vida + cura_rolada)
        cura_efetiva = self._vida - vida_anterior

        return AcaoResultado(
            tipo="cura",
            ator=self._nome,
            alvo=self._nome,
            golpe=nome_habilidade,
            valor=cura_efetiva,
            dano_base=cura_max,
            vida_alvo=self._vida,
            mensagem=f"{self._nome} usou {nome_habilidade} e recuperou {cura_efetiva} de HP!",
        )

    @abstractmethod
    def curar(self, cura_max: int = 20) -> AcaoResultado:
        """Cada subclasse define sua própria especialidade de cura."""


class Guerreiro(Personagem):
    """Combate corpo a corpo com alta resistência e escudo firme."""

    def __init__(self, nome: str = "Guerreiro", vida_maxima: int = 120) -> None:
        super().__init__(nome, vida_maxima)
        self._golpes = ["Espada", "Uso de escudo", "Corpo a corpo"]

    def curar(self, cura_max: int = 18) -> AcaoResultado:
        return self._aplicar_cura(cura_max, "Fôlego de Ferro")


class Mago(Personagem):
    """Especialista em magias elementais e recuperação arcana superior."""

    def __init__(self, nome: str = "Mago", vida_maxima: int = 100) -> None:
        super().__init__(nome, vida_maxima)
        self._golpes = ["Bola de fogo", "Magia arcana", "Congelar"]

    def curar(self, cura_max: int = 28) -> AcaoResultado:
        return self._aplicar_cura(cura_max, "Cura Arcana")


class Orc(Personagem):
    """Inimigo brutal de alta vitalidade e golpes pesados."""

    def __init__(self, nome: str = "Orc", vida_maxima: int = 140) -> None:
        super().__init__(nome, vida_maxima)
        self._golpes = ["Machado pesado", "Investida brutal", "Esmagar"]

    def curar(self, cura_max: int = 14) -> AcaoResultado:
        return self._aplicar_cura(cura_max, "Rugido Selvagem")
