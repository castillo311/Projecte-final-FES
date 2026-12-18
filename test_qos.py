import unittest
from models import Connexio, Llindar, Servei


class TestQoS(unittest.TestCase):
    def test_llindar_latencia(self) -> None:
        llindar = Llindar(ideal=50, limit=150, pes=35, mes_es_millor=False)
        self.assertAlmostEqual(llindar.calcular_puntuacio(55), 95.0)

    def test_fora_de_limit(self) -> None:
        servei = Servei(
            nom="VoIP",
            llindars={
                "baixada_mbps": Llindar(1, 0.1, 10, True),
                "pujada_mbps": Llindar(1, 0.1, 10, True),
                "latencia_ms": Llindar(50, 150, 35, False),
                "jitter_ms": Llindar(10, 30, 25, False),
                "perdua_pct": Llindar(0.5, 1.0, 20, False),
            },
        )
        sat = Connexio("Satèl·lit", "satèl·lit", 600, 600, 600, 2, 0.1)
        self.assertEqual(servei.avaluar(sat).estat, "Malament")


if __name__ == "__main__":
    unittest.main()


