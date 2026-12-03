"""Demonstrador em terminal (Rich) reutilizando exatamente o mesmo domínio POO."""

from rich import print
from rich.table import Table

from src.domain.models import AcaoResultado, Guerreiro, Mago, Orc


def imprimir_resultado(res: AcaoResultado) -> None:
    tabela = Table(title="Combate RPG (CLI)")
    tabela.add_column("Atacante / Ator")
    tabela.add_column("Alvo")
    tabela.add_column("Ação")
    tabela.add_column("Valor")
    tabela.add_column("HP do Alvo")
    tabela.add_row(res.ator, res.alvo, res.golpe, str(res.valor), str(res.vida_alvo))
    print(tabela)
    print(f"[cyan]{res.mensagem}[/cyan]\n")


def main() -> None:
    heroi = Guerreiro("Arthur")
    mago = Mago("Merlin")
    orc = Orc("Grom")

    imprimir_resultado(heroi.atacar(orc, 35))
    imprimir_resultado(orc.defender())
    imprimir_resultado(mago.atacar(orc, 30))
    imprimir_resultado(orc.curar())


if __name__ == "__main__":
    main()
