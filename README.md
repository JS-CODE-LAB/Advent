# Advent for Home Assistant

![Advent icon](custom_components/advent/brand/icon.png)

Alternative framed artwork: [PNG](assets/advent-alternative.png).

[Česky — kompletní návod](README.cs.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)

Advent is an unofficial, local-only Home Assistant integration that calculates Advent dates, the number of candles to light, countdowns and seasonal lighting schedules based on local solar events. No account, external API or cloud is required. It provides 17 entities and English and Czech translations.

## Requirements

Home Assistant Core 2026.3 or later (minimum declared for local branding). The built-in Marketplace is available from 2026.11; older supported versions can use HACS. Set the correct location and time zone in Home Assistant. The integration supports a single configuration entry. It does not directly operate any physical lights or candles: use an automation with your own light or switch entities.

## Installation

<!-- The repository URL assumes JS-CODE-LAB/advent; see PUBLISHING.md before release. -->
[![Open in Home Assistant](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=JS-CODE-LAB&repository=advent&category=integration)

**Marketplace (2026.11+) / HACS:** open the repository link above, or add `https://github.com/JS-CODE-LAB/advent` as a custom repository, category Integration. Download Advent and restart if requested. Once listed in the default catalog, search for Advent directly.

**Manual:** extract the repository ZIP and copy `custom_components/advent` to `/config/custom_components/advent`. Restart Home Assistant. Do not copy the repository root into the integration folder.

Go to **Settings → Devices & services → Add integration → Advent** and complete the form. To update manually, back up your installation, replace the integration directory, then restart. Do not remove the configuration entry when updating. To uninstall, delete the integration entry, remove the files via Marketplace/HACS or manually, and restart.

## Configuration

| Setting | Values / default |
|---|---|
| Evening event | Civil dusk (default) or sunset |
| Morning event | Civil dawn (default) or sunrise |
| Switch-on / switch-off offsets | −240 to +240 minutes; default 0; negative = earlier |
| Extension preset | None (default), through January 6, or custom |
| Custom extension | 0–60 days after December 24 |

Use the integration's Configure option or the exposed number/select entities to change the schedule. Setting the extension number selects the custom preset automatically.

## Entities

The stable keys below identify the entities in code, not necessarily their actual entity IDs. HA assigns entity IDs based on language, registry and naming; verify them under Settings → Devices & services → Advent.

| Platform | Key | Purpose |
|---|---|---|
| binary_sensor | advent_active | Advent period active |
| binary_sensor | lighting | Scheduled seasonal lighting state |
| sensor | dusk | Today's selected evening event |
| sensor | dawn | Today's selected morning event |
| sensor | candles | Number of candles, 0–4 |
| sensor | next_candle | Countdown to next candle; status when all four are lit |
| sensor | time_to_start | Countdown to Advent; status when active |
| sensor | time_to_end | Countdown to end of current or upcoming Advent |
| sensor | start_date | First Advent Sunday |
| sensor | end_date | Last inclusive day |
| sensor | light_on | Next lighting start (timestamp) |
| sensor | light_off | Next lighting stop (timestamp) |
| sensor | extension | Effective extension days |
| number | on_offset | Switch-on offset (minutes) |
| number | off_offset | Switch-off offset (minutes) |
| number | extension_days | Extension days |
| select | extension_mode | Extension preset |

Countdown attributes: `months`, `days`, `hours`, `minutes`, `total_minutes`, `target`. They are absent where a countdown is not applicable. Elapsed `total_minutes` accounts for time zone transitions; calendar units describe local calendar time. Text states use the Home Assistant system language (Czech or English), not individual users' profile languages. Unknown solar timestamps can occur at extreme latitudes; nights without a valid pair of events are skipped.

## Calendar and lighting behavior

The fourth Advent Sunday is the Sunday on or before December 24. The first is 21 days earlier. Candles increase at local midnight each Advent Sunday. The period ends at midnight after the last inclusive day. Extending to Three Kings adds 13 days, through January 6; the last lighting night ends on January 7 in the morning. The lighting sensor can remain on after the Advent period sensor becomes off, until the last morning event (including offset). Overlapping lighting windows are merged. Values refresh every minute and at scheduled lighting transitions.

## Example automation

Replace both IDs below with your real entities. This example synchronizes on a change and when HA starts, and ignores unavailable states. Paste into the YAML editor for a single automation.

```yaml
alias: Advent lighting
triggers:
  - trigger: state
    entity_id: binary_sensor.advent_advent_lighting
    to:
      - "on"
      - "off"
  - trigger: homeassistant
    event: start
conditions:
  - condition: template
    value_template: "{{ states('binary_sensor.advent_advent_lighting') in ['on', 'off'] }}"
actions:
  - if:
      - condition: state
        entity_id: binary_sensor.advent_advent_lighting
        state: "on"
    then:
      - action: light.turn_on
        target:
          entity_id: light.advent_lights
    else:
      - action: light.turn_off
        target:
          entity_id: light.advent_lights
mode: restart
```

For a switch, use `switch.turn_on` and `switch.turn_off`. Use only suitable electric lighting devices; do not automate real flame candles.

## Troubleshooting and support

If setup fails, inspect Settings → System → Logs and check the folder layout and Core version. Verify location, time zone, offsets and extension preset if times are unexpected. If an icon is stale after an update, reload the browser and allow the brand cache to refresh. Report reproducible issues with version and relevant logs, without private data, in [GitHub Issues](https://github.com/JS-CODE-LAB/advent/issues).

Advent is a community integration, not affiliated with or endorsed by Home Assistant. See the [license](LICENSE). For maintainers, see [publication checklist](PUBLISHING.md) and [test instructions](TESTING.md).
