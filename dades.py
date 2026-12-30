import csv
import json
import math
from models import Connexio, Llindar, Resultat, Servei

PARAMS_MES_ES_MILLOR = {"baixada_mbps", "pujada_mbps"}
PARAMS_OBLIGATORIS = (
    "baixada_mbps",
    "pujada_mbps",
    "latencia_ms",
    "jitter_ms",
    "perdua_pct",
)


def _a_float(valor: object) -> float:
    if isinstance(valor, bool):
        raise ValueError("No pot ser un booleà.")
    num = float(valor)
    if not math.isfinite(num):
        raise ValueError("Ha de ser un número finit.")
    return num


def validar_connexio(
    nom: str,
    tipus: str,
    baixada_raw: object,
    pujada_raw: object,
    latencia_raw: object,
    jitter_raw: object,
    perdua_raw: object,
) -> tuple[Connexio | None, str | None]:
    nom = str(nom).strip()
    tipus = str(tipus).strip()

    if not nom:
        return None, "El nom de la connexió està buit."
    if not tipus:
        return None, "El tipus de la connexió està buit."

    try:
        baixada = _a_float(baixada_raw)
        pujada = _a_float(pujada_raw)
        latencia = _a_float(latencia_raw)
        jitter = _a_float(jitter_raw)
        perdua = _a_float(perdua_raw)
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
    columnes_esperades = {
        "nom",
        "tipus",
        "baixada_mbps",
        "pujada_mbps",
        "latencia_ms",
        "jitter_ms",
        "perdua_pct",
    }

    try:
        with open(ruta, mode="r", encoding="utf-8", newline="") as f:
            lector = csv.DictReader(f)
            if not lector.fieldnames:
                errors.append("El fitxer CSV està buit o no té capçalera.")
                return connexions, errors

            lector.fieldnames = [col.strip() for col in lector.fieldnames]
            if not columnes_esperades.issubset(set(lector.fieldnames)):
                errors.append(
                    "Capçalera CSV invàlida. Columnes requerides: "
                    + ", ".join(sorted(columnes_esperades))
                )
                return connexions, errors

            noms_vistos: set[str] = set()
            for num_fila, fila in enumerate(lector, start=2):
                connexio, error = validar_connexio(
                    fila.get("nom") or "",
                    fila.get("tipus") or "",
                    fila.get("baixada_mbps") or "",
                    fila.get("pujada_mbps") or "",
                    fila.get("latencia_ms") or "",
                    fila.get("jitter_ms") or "",
                    fila.get("perdua_pct") or "",
                )
                if error:
                    errors.append(f"Fila {num_fila}: {error}")
                elif connexio is not None:
                    clau_nom = connexio.nom.lower()
                    if clau_nom in noms_vistos:
                        errors.append(f"Fila {num_fila}: Nom de connexió duplicat '{connexio.nom}'.")
                        continue
                    noms_vistos.add(clau_nom)
                    connexions.append(connexio)
    except FileNotFoundError:
        errors.append(f"No s'ha trobat el fitxer '{ruta}'.")
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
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
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"Error en llegir el fitxer '{ruta}': {exc}")
        return serveis, errors

    if not isinstance(dades, dict) or not dades:
        errors.append("El fitxer JSON ha de contenir un objecte amb almenys un servei.")
        return serveis, errors

    for nom_servei, config in dades.items():
        if not isinstance(nom_servei, str) or not nom_servei.strip():
            errors.append("S'ha trobat un servei amb el nom buit.")
            continue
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
                ideal = _a_float(info["ideal"])
                limit = _a_float(info["limit"])
                pes = _a_float(info["pes"])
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
            if mes_es_millor:
                if limit < 0 or ideal < limit:
                    errors.append(
                        f"Servei '{nom_servei}', paràmetre '{param}': cal que 0 <= limit <= ideal."
                    )
                    servei_valid = False
                    continue
            else:
                if ideal < 0 or limit < ideal:
                    errors.append(
                        f"Servei '{nom_servei}', paràmetre '{param}': cal que 0 <= ideal <= limit."
                    )
                    servei_valid = False
                    continue
                if param == "perdua_pct" and limit > 100.0:
                    errors.append(
                        f"Servei '{nom_servei}', paràmetre '{param}': el límit no pot superar el 100%."
                    )
                    servei_valid = False
                    continue

            llindars[param] = Llindar(ideal=ideal, limit=limit, pes=pes, mes_es_millor=mes_es_millor)

        if servei_valid:
            if sum(ll.pes for ll in llindars.values()) <= 0:
                errors.append(f"Servei '{nom_servei}': la suma dels pesos ha de ser superior a 0.")
            else:
                serveis[nom_servei] = Servei(nom=nom_servei, llindars=llindars)

    return serveis, errors


def exportar_resultats_json(
    ruta: str,
    resultats: dict[tuple[str, str], Resultat],
    recomanacions: dict[str, tuple[Connexio, Resultat]],
) -> tuple[bool, str]:
    sortida: dict[str, dict] = {"resultats": {}, "recomanacions": {}}

    for (nom_connexio, nom_servei), resultat in resultats.items():
        sortida["resultats"].setdefault(nom_connexio, {})[nom_servei] = {
            "puntuacio": resultat.puntuacio,
            "estat": resultat.estat,
            "parametres_fallats": resultat.parametres_fallats,
            "detall_parametres": resultat.detall_parametres,
        }

    for nom_servei, (connexio, resultat) in recomanacions.items():
        sortida["recomanacions"][nom_servei] = {
            "connexio": connexio.nom,
            "puntuacio": resultat.puntuacio,
            "estat": resultat.estat,
            "latencia_ms": connexio.latencia_ms,
        }

    try:
        with open(ruta, mode="w", encoding="utf-8") as f:
            json.dump(sortida, f, indent=2, ensure_ascii=False)
        return True, f"Resultats exportats correctament a '{ruta}'."
    except OSError as exc:
        return False, f"No s'ha pogut desar el fitxer '{ruta}': {exc}"
