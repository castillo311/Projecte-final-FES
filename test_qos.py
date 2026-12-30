import json
import os
import tempfile
import unittest
from comparador import Comparador
from dades import (
    carregar_connexions_csv,
    carregar_serveis_json,
    exportar_resultats_json,
    validar_connexio,
)
from models import Connexio, Llindar, Servei


class TestQoS(unittest.TestCase):
    def _crear_voip(self) -> Servei:
        return Servei(
            nom="VoIP",
            llindars={
                "baixada_mbps": Llindar(1, 0.1, 10, True),
                "pujada_mbps": Llindar(1, 0.1, 10, True),
                "latencia_ms": Llindar(50, 150, 35, False),
                "jitter_ms": Llindar(10, 30, 25, False),
                "perdua_pct": Llindar(0.5, 1.0, 20, False),
            },
        )

    def test_llindar_latencia_exemple_l2(self) -> None:
        llindar = Llindar(ideal=50, limit=150, pes=35, mes_es_millor=False)
        self.assertAlmostEqual(llindar.calcular_puntuacio(55), 95.0)
        self.assertAlmostEqual(llindar.calcular_puntuacio(40), 100.0)
        self.assertAlmostEqual(llindar.calcular_puntuacio(200), 0.0)

    def test_llindar_velocitat_mes_es_millor(self) -> None:
        llindar = Llindar(ideal=25, limit=5, pes=60, mes_es_millor=True)
        self.assertAlmostEqual(llindar.calcular_puntuacio(15), 50.0)
        self.assertAlmostEqual(llindar.calcular_puntuacio(30), 100.0)
        self.assertAlmostEqual(llindar.calcular_puntuacio(2), 0.0)

    def test_excepcio_parametre_fora_de_limit(self) -> None:
        servei = self._crear_voip()
        sat = Connexio("Satèl·lit", "satèl·lit", 600, 600, 600, 2, 0.1)
        resultat = servei.avaluar(sat)
        self.assertEqual(resultat.estat, "Malament")
        self.assertIn("latencia_ms", resultat.parametres_fallats)

    def test_estats_puntuacio(self) -> None:
        servei = self._crear_voip()

        be = Connexio("A", "fibra", 10, 10, 50, 10, 0.5)
        self.assertEqual(servei.avaluar(be).estat, "Bé")

        limitada = Connexio("B", "4G", 10, 10, 100, 20, 0.75)
        res_lim = servei.avaluar(limitada)
        self.assertAlmostEqual(res_lim.puntuacio, 60.0)
        self.assertEqual(res_lim.estat, "Amb limitacions")
        self.assertEqual(res_lim.parametres_fallats, [])

        baixa = Connexio("C", "ADSL", 10, 10, 150, 30, 1.0)
        res_baixa = servei.avaluar(baixa)
        self.assertAlmostEqual(res_baixa.puntuacio, 20.0)
        self.assertEqual(res_baixa.estat, "Malament")
        self.assertEqual(res_baixa.parametres_fallats, [])

    def test_desempat_per_latencia(self) -> None:
        servei = Servei(
            nom="Navegació web",
            llindars={
                "baixada_mbps": Llindar(10, 1, 40, True),
                "pujada_mbps": Llindar(2, 0.5, 10, True),
                "latencia_ms": Llindar(80, 300, 30, False),
                "jitter_ms": Llindar(30, 100, 5, False),
                "perdua_pct": Llindar(1.0, 3.0, 15, False),
            },
        )
        comp = Comparador()
        comp.afegir_connexio(Connexio("Línia A", "fibra", 100, 100, 25, 2, 0.0))
        comp.afegir_connexio(Connexio("Línia B", "fibra", 100, 100, 10, 2, 0.0))
        comp.establir_serveis({"Navegació web": servei})
        comp.avaluar_tot()

        millor_resultat = comp.millor_connexio_per_servei("Navegació web")
        self.assertIsNotNone(millor_resultat)
        assert millor_resultat is not None
        self.assertEqual(millor_resultat[0].nom, "Línia B")

    def test_validar_connexio_valida(self) -> None:
        connexio, error = validar_connexio("Fibra", "fibra", "600", "600", "8", "2", "0.1")
        self.assertIsNone(error)
        self.assertIsNotNone(connexio)
        assert connexio is not None
        self.assertEqual(connexio.nom, "Fibra")
        self.assertEqual(connexio.baixada_mbps, 600.0)

    def test_validar_connexio_errors_habituals(self) -> None:
        casos = [
            ("", "fibra", "100", "50", "10", "2", "0.1"),
            ("Negativa", "fibra", "-5", "50", "10", "2", "0.1"),
            ("Text", "fibra", "100", "50", "abc", "2", "0.1"),
            ("PerduaAlta", "fibra", "100", "50", "10", "2", "120"),
        ]
        for args in casos:
            connexio, error = validar_connexio(*args)
            self.assertIsNone(connexio)
            self.assertIsNotNone(error)

    def test_csv_inexistent(self) -> None:
        connexions, errors = carregar_connexions_csv("no_existeix_12345.csv")
        self.assertEqual(connexions, [])
        self.assertEqual(len(errors), 1)

    def test_csv_amb_fila_erronia(self) -> None:
        contingut = (
            "nom,tipus,baixada_mbps,pujada_mbps,latencia_ms,jitter_ms,perdua_pct\n"
            "Fibra 600,fibra,600,600,8,2,0.1\n"
            "Dolenta,fibra,-5,50,10,2,0.1\n"
            "4G,4G,45,15,60,15,0.5\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "test.csv")
            with open(ruta, mode="w", encoding="utf-8") as f:
                f.write(contingut)

            connexions, errors = carregar_connexions_csv(ruta)
            self.assertEqual(len(connexions), 2)
            self.assertEqual(len(errors), 1)
            self.assertIn("Fila 3", errors[0])

    def test_json_inexistent_i_mal_format(self) -> None:
        serveis, errors = carregar_serveis_json("no_existeix_12345.json")
        self.assertEqual(serveis, {})
        self.assertEqual(len(errors), 1)

        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "mal.json")
            with open(ruta, mode="w", encoding="utf-8") as f:
                f.write("{ json trencat")

            serveis, errors = carregar_serveis_json(ruta)
            self.assertEqual(serveis, {})
            self.assertEqual(len(errors), 1)

    def test_exportar_resultats_json(self) -> None:
        comp = Comparador()
        comp.afegir_connexio(Connexio("Fibra", "fibra", 600, 600, 8, 2, 0.1))
        comp.establir_serveis({"VoIP": self._crear_voip()})
        comp.avaluar_tot()

        with tempfile.TemporaryDirectory() as tmpdir:
            ruta = os.path.join(tmpdir, "sortida.json")
            ok, _ = exportar_resultats_json(ruta, comp.resultats, comp.recomanacions())
            self.assertTrue(ok)

            with open(ruta, mode="r", encoding="utf-8") as f:
                dades = json.load(f)

            self.assertIn("resultats", dades)
            self.assertIn("recomanacions", dades)
            self.assertIn("detall_parametres", dades["resultats"]["Fibra"]["VoIP"])
            self.assertEqual(dades["recomanacions"]["VoIP"]["connexio"], "Fibra")


if __name__ == "__main__":
    unittest.main()
