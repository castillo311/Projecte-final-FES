from comparador import Comparador
from dades import carregar_connexions_csv, carregar_serveis_json, validar_connexio


def mostrar_menu() -> None:
    print("\n=== CALCULADORA I COMPARADOR DE QoS ===")
    print("1. Carregar connexions (CSV)")
    print("2. Carregar serveis (JSON)")
    print("3. Afegir una connexió manualment")
    print("4. Veure taula comparativa i recomanacions")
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
        comparador.afegir_connexio(connexio)
        print(f"[OK] Connexió '{connexio.nom}' afegida.")


def mostrar_taula_comparativa(comparador: Comparador) -> None:
    if not comparador.connexions:
        print("\n[AVÍS] No hi ha cap connexió carregada.")
        return
    if not comparador.serveis:
        print("\n[AVÍS] No hi ha cap servei carregat.")
        return

    comparador.avaluar_tot()
    noms_serveis = list(comparador.serveis.keys())

    amplada_nom = max(14, max(len(c.nom) for c in comparador.connexions) + 2)
    amplada_col = 20

    capcalera = f"{'Connexió'.ljust(amplada_nom)}" + "".join(
        s[: amplada_col - 1].ljust(amplada_col) for s in noms_serveis
    )
    print("\n" + capcalera)
    print("-" * len(capcalera))

    for connexio in comparador.connexions:
        fila = connexio.nom.ljust(amplada_nom)
        for nom_servei in noms_serveis:
            res = comparador.resultats[(connexio.nom, nom_servei)]
            celda = f"{res.puntuacio:.1f} ({res.estat})"
            fila += celda[: amplada_col - 1].ljust(amplada_col)
        print(fila)

    print("\n-- Recomanació per servei --")
    for nom_servei, (connexio, res) in comparador.recomanacions().items():
        print(f"* {nom_servei}: {connexio.nom} ({res.puntuacio:.1f} pts, {res.estat}, {connexio.latencia_ms} ms)")


def executar_aplicacio() -> None:
    comparador = Comparador()

    while True:
        mostrar_menu()
        opcio = input("Tria una opció: ").strip()

        if opcio == "1":
            ruta = input("Ruta del fitxer CSV (Enter per 'connexions_exemple.csv'): ").strip()
            ruta = ruta or "connexions_exemple.csv"
            connexions, errors = carregar_connexions_csv(ruta)
            for c in connexions:
                comparador.afegir_connexio(c)
            print(f"[OK] S'han carregat {len(connexions)} connexions.")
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

        elif opcio == "0":
            print("Fins aviat!")
            break

        else:
            print("[ERROR] Opció no vàlida. Escriu un número del 0 al 4.")
