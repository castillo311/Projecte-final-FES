from models import Connexio, Resultat, Servei


class Comparador:
    def __init__(self) -> None:
        self.connexions: list[Connexio] = []
        self.serveis: dict[str, Servei] = {}
        self.resultats: dict[tuple[str, str], Resultat] = {}

    def afegir_connexio(self, connexio: Connexio) -> bool:
        """Afegeix una connexió nova o actualitza l'existent si té el mateix nom.

        Retorna True si s'ha afegit com a nova, False si s'ha actualitzat.
        """
        for i, existent in enumerate(self.connexions):
            if existent.nom.lower() == connexio.nom.lower():
                self.connexions[i] = connexio
                return False
        self.connexions.append(connexio)
        return True

    def establir_serveis(self, serveis: dict[str, Servei]) -> None:
        self.serveis = serveis

    def avaluar_tot(self) -> dict[tuple[str, str], Resultat]:
        self.resultats.clear()
        for connexio in self.connexions:
            for nom_servei, servei in self.serveis.items():
                self.resultats[(connexio.nom, nom_servei)] = servei.avaluar(connexio)
        return self.resultats

    def millor_connexio_per_servei(self, nom_servei: str) -> tuple[Connexio, Resultat] | None:
        if not self.connexions or nom_servei not in self.serveis:
            return None

        candidats: list[tuple[Connexio, Resultat]] = []
        for connexio in self.connexions:
            clau = (connexio.nom, nom_servei)
            if clau in self.resultats:
                candidats.append((connexio, self.resultats[clau]))

        if not candidats:
            return None

        # Màxima puntuació; en cas d'empat, menor latència
        return max(candidats, key=lambda item: (item[1].puntuacio, -item[0].latencia_ms))

    def recomanacions(self) -> dict[str, tuple[Connexio, Resultat]]:
        res: dict[str, tuple[Connexio, Resultat]] = {}
        for nom_servei in self.serveis:
            millor = self.millor_connexio_per_servei(nom_servei)
            if millor is not None:
                res[nom_servei] = millor
        return res
