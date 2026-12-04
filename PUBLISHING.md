# Postup zveřejnění / publication checklist

## Předpoklady k potvrzení vlastníkem

- Navržený repozitář: `JS-CODE-LAB/advent`; identifikátor správce `@JS-CODE-LAB` v manifestu je předpoklad, nikoli ověřený vlastník tohoto projektu. Uprav manifest, README a odkazy, pokud skutečný repozitář nebo správce bude jiný. Pokud je JS-CODE-LAB organizace, použij skutečného správce nebo platný tým.
- Navržená licence MIT a označení copyrightu `2026 Advent contributors`. Vlastník musí potvrdit, že má právo pod MIT zveřejnit dodaný kód a dokumentaci; případně doplní přesného držitele práv. Grafické podklady jsou přiložené na žádost uživatele; nepředstavují licenci k ochranným známkám třetích stran.
- Verze 1.0.2, minimum HA 2026.3.0 kvůli lokálním obrázkům. Funkčnost ověř na skutečném HA před veřejným vydáním (viz TESTING.md).
- Výchozí grafika je uživatelem vybraná varianta se zlatým domečkem a zlatým jmelím, bez symbolu Home Assistant a Wi-Fi. Průhledné ikony jsou v `custom_components/advent/brand/` (256 a 512 px), plné rozlišení v `assets/advent-original.png`. Alternativní zelená varianta se zlatým rámem je v `assets/advent-alternative.png` a ve velikostech 256/512 px jako `assets/advent-framed-256.png` a `assets/advent-framed-512.png`. Schválení Marketplace není dosud ověřeno.

## GitHub

1. Vytvoř veřejný repozitář `advent`, nahraj obsah archivu do jeho kořene včetně skryté složky `.github`. Zapni Issues. Nepřidávej nadřazený adresář.
2. Nastav popis: `Advent calendar, candles and seasonal lighting for Home Assistant.` Topics: `home-assistant`, `hacs`, `home-assistant-integration`, `advent`, `christmas`, `automation`.
3. Zkontroluj v Actions úspěšnost HACS validation, Hassfest i Calculation tests. Nepoužívej `ignore` k obcházení kontrol. Pokud validace neprojde, oprav problém a opakuj.
4. Publikuj plnohodnotný GitHub Release `v1.0.2` z otestovaného commitu, nikoli jen tag nebo draft. Release notes převezmi z CHANGELOG.md. Pro tuto strukturu není nutný vlastní release ZIP; Marketplace/HACS načte soubory z tagu. Kořenový ZIP z tohoto předání slouží k importu repozitáře.
5. Ověř instalaci jako vlastní repozitář z Marketplace/HACS. Před přijetím do katalogu ji ostatní mohou instalovat stejným postupem.

## Výchozí katalog

1. Fork `https://github.com/hacs/default` pod osobním účtem vlastníka nebo hlavního přispěvatele.
2. Z větve `master` vytvoř novou větev a abecedně vlož `JS-CODE-LAB/advent` (nebo potvrzenou skutečnou adresu) do JSON seznamu `integration`.
3. Otevři PR, vyplň šablonu, přilož odkaz na release a úspěšné běhy HACS/Hassfest. Neupravuj jiné položky. Po schválení katalog načte novou integraci v příštím cyklu.

## Oficiální dokumentace

- https://contributors.home-assistant.io/marketplace/guides/integrations/
- https://contributors.home-assistant.io/marketplace/guides/catalog/
- https://contributors.home-assistant.io/marketplace/reference/validation/
- https://contributors.home-assistant.io/core/integrations/brands/
- https://github.com/hacs/action
- https://github.com/home-assistant/actions

Ověřeno proti publikovaným pravidlům 4. 12. 2026. Tento archiv nezakládá GitHub repozitář, nevytváří release a neodesílá PR.
