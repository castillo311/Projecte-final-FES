from comparador import Comparador
from dades import (
    carregar_connexions_csv,
    carregar_serveis_json,
    exportar_resultats_json,
    validar_connexio,
)


def mostrar_menu() -> None:
    print("\n=== CALCULADORA I COMPARADOR DE QoS ===")
    print("1. Carregar connexions (CSV)")
    print("2. Carregar serveis (JSON)")
    print("3. Afegir una connexió manualment")
    print("4. Veure taula comparativa i recomanacions")
    print("5. Exportar resultats a JSON")
    print("0. Sortir")


def demanar_connexio_manual(comparador: Comparador) -> None:
    print("\n-- Afegir connexió manual --")
    nom = input("Nom: ")
    tipus = input("Tipus (fibra, 4G, 5G, satèl·lit...): ")
    baixada = input("Velocitat de baixada (Mbps): ")
    pujada = input("Velocitat de pujada (Mbps): ")
    latencia = input("Latència (ms): ")
    jitter = input("Jitter (ms): ")
    perdua = input("Pèrdua de paquets (%): ")

    connexio, error = validar_connexio(nom, tipus, baixada, pujada, latencia, jitter, perdua)
    if error:
        print(f"[ERROR] {error}")
    elif connexio is not None:
        es_nova = comparador.afegir_connexio(connexio)
        accio = "afegida" if es_nova else "actualitzada"
        print(f"[OK] Connexió '{connexio.nom}' {accio}.")


def mostrar_taula_comparativa(comparador: Comparador) -> None:
    if not comparador.connexions:
        print("\n[AVÍS] No hi ha cap connexió carregada.")
        return
    if not comparador.serveis:
        print("\n[AVÍS] No hi ha cap servei carregat.")
        return

    comparador.avaluar_tot()
    noms_serveis = list(comparador.serveis.keys())

    amplada_nom = max(12, max(len(c.nom) for c in comparador.connexions)) + 2
    amplades_serveis: dict[str, int] = {}
    for nom_servei in noms_serveis:
        max_celda = max(
            len(
                f"{comparador.resultats[(c.nom, nom_servei)].puntuacio:.1f} "
                f"({comparador.resultats[(c.nom, nom_servei)].estat})"
            )
            for c in comparador.connexions
        )
        amplades_serveis[nom_servei] = max(len(nom_servei), max_celda) + 2

    capcalera = "Connexió".ljust(amplada_nom) + "".join(
        nom_servei.ljust(amplades_serveis[nom_servei]) for nom_servei in noms_serveis
    )
    print("\n" + capcalera)
    print("-" * len(capcalera))

    for connexio in comparador.connexions:
        fila = connexio.nom.ljust(amplada_nom)
        for nom_servei in noms_serveis:
            res = comparador.resultats[(connexio.nom, nom_servei)]
            celda = f"{res.puntuacio:.1f} ({res.estat})"
            fila += celda.ljust(amplades_serveis[nom_servei])
        print(fila)

    print("\n-- Recomanació per servei --")
    for nom_servei, (connexio, res) in comparador.recomanacions().items():
        detall_falla = ""
        if res.parametres_fallats:
            detall_falla = f" | fora de límit: {', '.join(res.parametres_fallats)}"
        print(
            f"* {nom_servei}: {connexio.nom} "
            f"({res.puntuacio:.1f} pts, {res.estat}, {connexio.latencia_ms:g} ms){detall_falla}"
        )


def executar_aplicacio() -> None:
    comparador = Comparador()

    while True:
        try:
            mostrar_menu()
            opcio = input("Tria una opció: ").strip()

            if opcio == "1":
                ruta = input("Ruta del fitxer CSV (Enter per 'connexions_exemple.csv'): ").strip()
                ruta = ruta or "connexions_exemple.csv"
                connexions, errors = carregar_connexions_csv(ruta)
                noves = 0
                actualitzades = 0
                for c in connexions:
                    if comparador.afegir_connexio(c):
                        noves += 1
                    else:
                        actualitzades += 1
                resum = f"[OK] S'han carregat {noves} connexions noves"
                if actualitzades:
                    resum += f" ({actualitzades} actualitzades)"
                print(resum + ".")
                for err in errors:
                    print(f"[ERROR] {err}")

            elif opcio == "2":
                ruta = input("Ruta del fitxer JSON (Enter per 'serveis_exemple.json'): ").strip()
                ruta = ruta or "serveis_exemple.json"
                serveis, errors = carregar_serveis_json(ruta)
                if serveis:
                    comparador.establir_serveis(serveis)
                print(f"[OK] S'han carregat {len(serveis)} serveis.")
                for err in errors:
                    print(f"[ERROR] {err}")

            elif opcio == "3":
                demanar_connexio_manual(comparador)

            elif opcio == "4":
                mostrar_taula_comparativa(comparador)

            elif opcio == "5":
                if not comparador.connexions or not comparador.serveis:
                    print("\n[AVÍS] Cal tenir connexions i serveis carregats abans d'exportar.")
                    continue
                comparador.avaluar_tot()
                ruta = input("Nom del fitxer de sortida (Enter per 'resultats.json'): ").strip()
                ruta = ruta or "resultats.json"
                ok, missatge = exportar_resultats_json(
                    ruta, comparador.resultats, comparador.recomanacions()
                )
                print(("[OK] " if ok else "[ERROR] ") + missatge)

            elif opcio == "0":
                print("Fins aviat!")
                break

            else:
                print("[ERROR] Opció no vàlida. Escriu un número del 0 al 5.")

        except (EOFError, KeyboardInterrupt):
            print("\nFins aviat!")
            break
