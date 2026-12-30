# Projecte-final-FES

# Calculadora i comparador de qualitat de servei (QoS)

**Projecte Final FES — UAB (curs 2026-2027)**  
**Versió:** Final (MVP complet)  
**Equip:** Biel Gómez Martí (1796615) i Joan Castillo Ibañez (1797361)

Aplicació de terminal en Python que avalua connexions de xarxa (fibra, 4G, 5G, satèl·lit...) davant dels requisits de diferents serveis (VoIP, videoconferència, streaming HD/4K, jocs en línia i navegació web), calcula una puntuació de 0 a 100, classifica cada combinació com a **Bé**, **Amb limitacions** o **Malament**, recomana la millor connexió per servei i permet exportar els resultats a JSON.

## Requisits
* Python 3.10 o superior.
* No requereix llibreries externes (només la llibreria estàndard de Python).

## Estructura del projecte
* `main.py`: punt d'entrada de l'aplicació.
* `interficie.py`: menú numèric, entrada manual, taula comparativa i exportació.
* `dades.py`: lectura, validació de fitxers CSV/JSON i exportació de resultats a JSON.
* `models.py`: classes `Connexio`, `Llindar`, `Resultat` i `Servei`.
* `comparador.py`: classe `Comparador` (avaluació global i recomanació amb desempat per latència).
* `connexions_exemple.csv`: connexions d'exemple (inclou una fila errònia per provar la validació).
* `serveis_exemple.json`: requisits i pesos orientatius dels 6 serveis (el límit de 150 ms de latència per a VoIP segueix la recomanació ITU-T G.114).
* `test_qos.py`: proves unitàries amb `unittest`.

## Com executar el programa
Situat a la carpeta del projecte:

```bash
python3 main.py
