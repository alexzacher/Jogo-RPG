import unittest

from src.domain.models import Guerreiro, Mago, Orc


class TestPersonagens(unittest.TestCase):
    def test_herois_e_orc_inicializam_com_vida_maxima(self) -> None:
        g = Guerreiro("Arthur")
        m = Mago("Merlin")
        o = Orc("Grom")

        self.assertEqual(g.vida, 120)
        self.assertEqual(m.vida, 100)
        self.assertEqual(o.vida, 140)
        self.assertTrue(g.esta_vivo and m.esta_vivo and o.esta_vivo)

    def test_ataque_reduz_vida_e_nao_fica_negativa(self) -> None:
        g = Guerreiro("Arthur", vida_maxima=100)
        o = Orc("Grom", vida_maxima=10)

        resultado = g.atacar(o, dano_max=50)
        self.assertEqual(resultado.tipo, "ataque")
        self.assertGreaterEqual(o.vida, 0)
        self.assertLessEqual(o.vida, 10)

    def test_defender_ativa_bloqueio_e_consome_apos_ataque(self) -> None:
        g = Guerreiro("Arthur", vida_maxima=100)
        o = Orc("Grom", vida_maxima=100)

        def_res = g.defender()
        self.assertEqual(def_res.tipo, "defesa")
        self.assertTrue(g.defendendo)

        atk_res = o.atacar(g, dano_max=20)
        self.assertTrue(atk_res.bloqueado)
        self.assertFalse(g.defendendo)
        self.assertLessEqual(atk_res.valor, 10)

    def test_curar_nao_ultrapassa_vida_maxima(self) -> None:
        m = Mago("Merlin", vida_maxima=100)
        m.receber_dano(10)
        res = m.curar(cura_max=50)
        self.assertEqual(res.tipo, "cura")
        self.assertLessEqual(m.vida, m.vida_maxima)

    def test_personagem_morto_nao_ataca_nem_cura(self) -> None:
        g = Guerreiro("Arthur", vida_maxima=5)
        o = Orc("Grom", vida_maxima=100)
        g._vida = 0

        self.assertFalse(g.esta_vivo)
        self.assertEqual(g.atacar(o).tipo, "invalido")
        self.assertEqual(g.curar().tipo, "invalido")


if __name__ == "__main__":
    unittest.main()
