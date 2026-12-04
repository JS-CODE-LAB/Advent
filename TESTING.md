# Ověření a testy / testing

Lokálně spuštěno v Pythonu 3.13: `python -m compileall -q custom_components` a `python -m unittest discover -s tests -v`. 11 testů prošlo. Testy používají minimální náhradu datumových pomocných funkcí HA; nejsou testem celého Home Assistantu. Instalace HA Core nebyla v prostředí dostupná. HACS/Hassfest jsou připravené jako GitHub Actions, nebyly zde spuštěny.

Testy pokrývají první a čtvrtou adventní neděli v letech 1900–2100, hranice období, počet svíček, prodloužení přes Nový rok, vlastní 60denní prodloužení, odpočet, změnu letního času a spojování překrývajících se intervalů.

## Před vydáním ověř na skutečné instalaci HA

- Čistá instalace a načtení všech 17 entit; české a anglické názvy a možnosti v konfiguraci.
- Aktualizace původní 1.0.0 bez odstranění config entry; identifikátory a automatizace zůstávají.
- Změna posunů a prodloužení přes dialog i number/select, bez chyb v protokolu.
- Správné časy slunečních událostí pro polohu HA; přechod binárního senzoru v plánovaný čas; chybějící sluneční události a překryv intervalů.
- Zapnutí/vypnutí automatizací po restartu; odstranění a opětovné přidání integrace.
- Zobrazení brand ikony a její cache v HA 2026.3+; Marketplace na 2026.11+.
- HACS, Hassfest a Calculation tests v GitHub Actions bez chyb.

## Spuštění samostatných testů

```sh
python -m pip install python-dateutil
python -m compileall -q custom_components
python -m unittest discover -s tests -v
```
