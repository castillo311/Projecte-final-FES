from dataclasses import dataclass, field


@dataclass
class Connexio:
    nom: str
    tipus: str
    baixada_mbps: float
    pujada_mbps: float
    latencia_ms: float
    jitter_ms: float
    perdua_pct: float


@dataclass
class Llindar:
    ideal: float
    limit: float
    pes: float
    mes_es_millor: bool = True

    def calcular_puntuacio(self, valor: float) -> float:
        if self.mes_es_millor:
            if valor >= self.ideal:
                return 100.0
            if valor < self.limit:
                return 0.0
            if self.ideal == self.limit:
                return 100.0
            return ((valor - self.limit) / (self.ideal - self.limit)) * 100.0
        else:
            if valor <= self.ideal:
                return 100.0
            if valor > self.limit:
                return 0.0
            if self.ideal == self.limit:
                return 100.0
            return ((self.limit - valor) / (self.limit - self.ideal)) * 100.0

    def fora_de_limit(self, valor: float) -> bool:
        if self.mes_es_millor:
            return valor < self.limit
        return valor > self.limit


@dataclass
class Resultat:
    puntuacio: float
    estat: str
    parametres_fallats: list[str] = field(default_factory=list)
    detall_parametres: dict[str, float] = field(default_factory=dict)


@dataclass
class Servei:
    nom: str
    llindars: dict[str, Llindar]

    def avaluar(self, connexio: Connexio) -> Resultat:
        valors = {
            "baixada_mbps": connexio.baixada_mbps,
            "pujada_mbps": connexio.pujada_mbps,
            "latencia_ms": connexio.latencia_ms,
            "jitter_ms": connexio.jitter_ms,
            "perdua_pct": connexio.perdua_pct,
        }

        suma_ponderada = 0.0
        suma_pesos = 0.0
        parametres_fallats: list[str] = []
        detall: dict[str, float] = {}

        for param, llindar in self.llindars.items():
            valor = valors[param]
            nota = llindar.calcular_puntuacio(valor)
            detall[param] = round(nota, 2)
            if llindar.fora_de_limit(valor):
                parametres_fallats.append(param)
            suma_ponderada += nota * llindar.pes
            suma_pesos += llindar.pes

        puntuacio_total = round(suma_ponderada / suma_pesos, 2) if suma_pesos > 0 else 0.0

        if parametres_fallats:
            estat = "Malament"
        elif puntuacio_total >= 80.0:
            estat = "Bé"
        elif puntuacio_total >= 50.0:
            estat = "Amb limitacions"
        else:
            estat = "Malament"

        return Resultat(
            puntuacio=puntuacio_total,
            estat=estat,
            parametres_fallats=parametres_fallats,
            detall_parametres=detall,
        )
