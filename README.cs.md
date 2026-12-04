# Advent – integrace pro Home Assistant

![Advent](custom_components/advent/brand/icon.png)

Alternativní grafika se zlatým rámečkem: [PNG](assets/advent-alternative.png).

[English](README.md) · [Historie verzí](CHANGELOG.md) · [Licence MIT](LICENSE)

Advent počítá adventní neděle, počet svíček, odpočty a stav adventního osvětlení podle slunečních událostí. Funguje lokálně, bez přihlášení, cloudu a dalších externích služeb. Obsahuje 17 entit a české i anglické překlady. Nejde o oficiální integraci Home Assistantu a neovládá přímo fyzické osvětlení.

## Požadavky a instalace

Deklarované minimum: Home Assistant Core 2026.3 (kvůli lokální grafice integrace). Od verze 2026.11 je k dispozici integrovaný Marketplace, u starších podporovaných verzí HACS. Zkontroluj správnou polohu a časové pásmo v Nastavení → Systém → Obecné.

### Marketplace / HACS

1. Otevři Marketplace nebo HACS.
2. Pokud Advent není v katalogu, přidej vlastní repozitář `https://github.com/JS-CODE-LAB/advent` s kategorií Integration (předpokládaná adresa; musí být zveřejněna vlastníkem).
3. Nainstaluj integraci a restartuj HA, pokud o to požádá.
4. Nastavení → Zařízení a služby → Přidat integraci → Advent.

### Ručně ze ZIP

Rozbal archiv, zkopíruj pouze složku `custom_components/advent` do `/config/custom_components/advent`, restartuj HA a přidej integraci. Aktualizaci prováděj nahrazením složky po záloze; stávající konfigurační záznam nemaž. Odinstalování: odeber integraci v Nastavení, odstraň její soubory a restartuj.

## Nastavení

| Parametr | Možnosti |
|---|---|
| Večerní událost | Občanský soumrak (výchozí), západ slunce |
| Ranní událost | Občanský rozbřesk (výchozí), východ slunce |
| Posuny zapnutí/vypnutí | −240 až +240 minut, výchozí 0; záporný = dříve |
| Prodloužení | Bez prodloužení (výchozí), do Tří králů, vlastní |
| Vlastní prodloužení | 0–60 dní po 24. prosinci |

Nastavení lze změnit přes Konfigurovat nebo přímo entitami `number` a `select`. Změna počtu dní přepne předvolbu na vlastní.

## Přehled entit

Skutečné ID závisí na jazyku a registru HA. Níže jsou stabilní interní klíče, nikoli pevně dané entity ID.

| Typ | Klíč | Český název / funkce |
|---|---|---|
| binary_sensor | advent_active | Adventní čas |
| binary_sensor | lighting | Adventní osvětlení |
| sensor | dusk | Soumrak / zvolená večerní událost |
| sensor | dawn | Rozbřesk / zvolená ranní událost |
| sensor | candles | Počet svíček (0–4) |
| sensor | next_candle | Čas do zapálení další svíčky |
| sensor | time_to_start | Čas do začátku adventu |
| sensor | time_to_end | Čas do konce adventu |
| sensor | start_date | Datum začátku adventu |
| sensor | end_date | Datum konce adventu (poslední den) |
| sensor | light_on | Další zapnutí osvětlení |
| sensor | light_off | Další vypnutí osvětlení |
| sensor | extension | Prodloužení adventu ve dnech |
| number | on_offset | Posun zapnutí osvětlení |
| number | off_offset | Posun vypnutí osvětlení |
| number | extension_days | Prodloužení – dny |
| select | extension_mode | Prodloužení – předvolba |

Odpočty obsahují atributy `months`, `days`, `hours`, `minutes`, `total_minutes`, `target`, pokud je odpočet aktuálně dostupný. Text odpočtu se řídí systémovým jazykem HA, nikoli jazykem jednotlivého uživatelského profilu. Pro jiné jazyky se použije angličtina.

## Pravidla adventního období

Čtvrtá adventní neděle je neděle nejpozději 24. prosince. První adventní neděle je o 21 dní dříve. Počet svíček se zvyšuje o půlnoci každé adventní neděle. Bez prodloužení končí advent 25. prosince v 00:00; poslední noc osvětlení končí až ranní událostí 25. prosince s nastaveným posunem. Při prodloužení do Tří králů je posledním dnem 6. ledna, poslední noc končí ráno 7. ledna. Svíčky zůstávají na hodnotě 4 po celou dobu prodloužení. Při chybějících slunečních událostech (např. v polárních oblastech) se neplatná noc přeskočí. Překrývající se intervaly se spojí. Výpočty se obnovují každou minutu a při plánované změně osvětlení.

## Příklad automatizace osvětlení

Následující YAML vlož do editoru jedné automatizace. Nahraď obě ID skutečnými entitami. Automatizace reaguje i na start HA a neprovádí akci při neznámém stavu senzoru.

```yaml
alias: Adventní osvětlení
triggers:
  - trigger: state
    entity_id: binary_sensor.advent_adventni_osvetleni
    to:
      - "on"
      - "off"
  - trigger: homeassistant
    event: start
conditions:
  - condition: template
    value_template: "{{ states('binary_sensor.advent_adventni_osvetleni') in ['on', 'off'] }}"
actions:
  - if:
      - condition: state
        entity_id: binary_sensor.advent_adventni_osvetleni
        state: "on"
    then:
      - action: light.turn_on
        target:
          entity_id: light.adventni_osvetleni
    else:
      - action: light.turn_off
        target:
          entity_id: light.adventni_osvetleni
mode: restart
```

Pokud ovládáš zásuvku, změň služby na `switch.turn_on` a `switch.turn_off`. Automatizuj pouze vhodné elektrické osvětlení, nikoli skutečné hořící svíčky.

## Řešení problémů

Pokud integraci nelze přidat, ověř adresář, verzi HA a protokoly (Nastavení → Systém → Protokoly). Nesprávné časy: ověř časové pásmo, zeměpisnou polohu, posuny a předvolbu prodloužení. Pokud se po aktualizaci nezmění obrázek, obnov stránku a zohledni cache obrázků HA. Chyby hlásit přes GitHub Issues s verzí integrace, verzí HA a anonymizovanou částí protokolu.

Integrace je neoficiální, není spojena s projektem Home Assistant. Licence MIT. Pro správce repozitáře: [postup zveřejnění](PUBLISHING.md), [testování](TESTING.md).
