import csv
import json
from models import Connexio, Llindar, Servei

PARAMS_MES_ES_MILLOR = {"baixada_mbps", "pujada_mbps"}
PARAMS_OBLIGATORIS = {
    "baixada_mbps",
    "pujada_mbps",
    "latencia_ms",
    "jitter_ms",
    "perdua_pct",
}


def validar_connexio(
    nom: str,
    tipus: str,
    baixada_raw: str | float,
    pujada_raw: str | float,
    latencia_raw: str | float,
    jitter_raw: str | float,
    perdua_raw: str | float,
) -> tuple[Connexio | None, str | None]:
    nom = str(nom).strip()
    tipus = str(tipus).strip()

    if not nom:
        return None, "El nom de la connexió està buit."
    if not tipus:
        return None, "El tipus de la connexió està buit."

    try:
        baixada = float(baixada_raw)
        pujada = float(pujada_raw)
        latencia = float(latencia_raw)
        jitter = float(jitter_raw)
        perdua = float(perdua_raw)
    except (ValueError, TypeError):
        return None, "Algun paràmetre numèric no és un número vàlid."

    if baixada < 0 or pujada < 0 or latencia < 0 or jitter < 0:
        return None, "Els valors de velocitat, latència i jitter no poden ser negatius."
    if not (0.0 <= perdua <= 100.0):
        return None, "La pèrdua de paquets ha d'estar entre 0 i 100%."

    return Connexio(nom, tipus, baixada, pujada, latencia, jitter, perdua), None


def carregar_connexions_csv(ruta: str) -> tuple[list[Connexio], list[str]]:
    connexions: list[Connexio] = []
    errors: list[str] = []

    try:
        with open(ruta, mode="r", encoding="utf-8", newline="") as f:
            lector = csv.DictReader(f)
            columnes_esperades = {
                "nom",
                "tipus",
                "baixada_mbps",
                "pujada_mbps",
                "latencia_ms",
                "jitter_ms",
                "perdua_pct",
            }
            if not lector.fieldnames or not columnes_esperades.issubset(set(lector.fieldnames)):
                errors.append(
                    "Capçalera CSV invàlida. Columnes requerides: "
                    + ", ".join(sorted(columnes_esperades))
                )
                return connexions, errors

            for num_fila, fila in enumerate(lector, start=2):
                connexio, error = validar_connexio(
                    fila.get("nom", ""),
                    fila.get("tipus", ""),
                    fila.get("baixada_mbps", ""),
                    fila.get("pujada_mbps", ""),
                    fila.get("latencia_ms", ""),
                    fila.get("jitter_ms", ""),
                    fila.get("perdua_pct", ""),
                )
                if error:
                    errors.append(f"Fila {num_fila}: {error}")
                elif connexio is not None:
                    connexions.append(connexio)
    except FileNotFoundError:
        errors.append(f"No s'ha trobat el fitxer '{ruta}'.")
    except OSError as exc:
        errors.append(f"Error en llegir el fitxer '{ruta}': {exc}")

    return connexions, errors


def carregar_serveis_json(ruta: str) -> tuple[dict[str, Servei], list[str]]:
    serveis: dict[str, Servei] = {}
    errors: list[str] = []

    try:
        with open(ruta, mode="r", encoding="utf-8") as f:
            dades = json.load(f)
    except FileNotFoundError:
        errors.append(f"No s'ha trobat el fitxer '{ruta}'.")
        return serveis, errors
    except json.JSONDecodeError as exc:
        errors.append(f"El JSON '{ruta}' té un error de format: {exc}")
        return serveis, errors
    except OSError as exc:
        errors.append(f"Error en llegir el fitxer '{ruta}': {exc}")
        return serveis, errors

    if not isinstance(dades, dict):
        errors.append("El fitxer JSON ha de contenir un objecte amb els serveis.")
        return serveis, errors

    for nom_servei, config in dades.items():
        if not isinstance(config, dict):
            errors.append(f"Servei '{nom_servei}': la configuració no és un objecte vàlid.")
            continue

        llindars: dict[str, Llindar] = {}
        servei_valid = True
        for param in PARAMS_OBLIGATORIS:
            if param not in config or not isinstance(config[param], dict):
                errors.append(f"Servei '{nom_servei}': falta el paràmetre '{param}'.")
                servei_valid = False
                continue

            info = config[param]
            try:
                ideal = float(info["ideal"])
                limit = float(info["limit"])
                pes = float(info["pes"])
            except (KeyError, ValueError, TypeError):
                errors.append(
                    f"Servei '{nom_servei}', paràmetre '{param}': falten ideal, limit o pes vàlids."
                )
                servei_valid = False
                continue

            if pes < 0:
                errors.append(f"Servei '{nom_servei}', paràmetre '{param}': el pes no pot ser negatiu.")
                servei_valid = False
                continue

            mes_es_millor = param in PARAMS_MES_ES_MILLOR
            llindars[param] = Llindar(ideal=ideal, limit=limit, pes=pes, mes_es_millor=mes_es_millor)

        if servei_valid:
            serveis[nom_servei] = Servei(nom=nom_servei, llindars=llindars)

    return serveis, errors
