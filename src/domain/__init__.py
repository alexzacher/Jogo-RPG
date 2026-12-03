"""Camada de domínio pura (POO) do RPG, desacoplada da interface gráfica."""

from src.domain.models import AcaoResultado, Guerreiro, Mago, Orc, Personagem

__all__ = ["AcaoResultado", "Guerreiro", "Mago", "Orc", "Personagem"]
