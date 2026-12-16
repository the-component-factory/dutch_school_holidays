# Dutch school holidays for Home Assistant

A Home Assistant custom integration that shows the Dutch school holidays (schoolvakanties) in a calendar. The data comes from the [Rijksoverheid open data API](https://opendata.rijksoverheid.nl/). The Ministry of Education, Culture and Science (OCW) publishes it.

## Features

Each region is one service in Home Assistant, with one calendar:

- Each school holiday is an all-day event from the first to the last day. The name is the name that the ministry uses, for example "Herfstvakantie" or "Zomervakantie".
- The calendar includes the holidays that are the same for all of the Netherlands, for example the Christmas holiday.
- The calendar state is on during a school holiday.

The API publishes several school years ahead. The integration fetches the data once a day.

## Installation

### Marketplace

1. In Home Assistant, go to **Settings** > **Marketplace**.
2. Add `https://github.com/the-component-factory/dutch_school_holidays` as a custom repository with the type **Integration**.
3. Install **Dutch school holidays**.

### Manual

Copy `custom_components/dutch_school_holidays` into the `custom_components` folder of your Home Assistant configuration. Then restart Home Assistant.

## Configuration

Go to **Settings** > **Devices & services** > **Add integration** and select **Dutch school holidays**. Select the region:

- **Noord**, **Midden** or **Zuid**. The region depends on the municipality of the school. See [the regions on rijksoverheid.nl](https://www.rijksoverheid.nl/themas/onderwijs/schoolvakanties/regios-schoolvakantie).

To show more regions, add the integration again for each region.

## Use cases

- Show the school holidays on a dashboard next to your family calendar.
- Turn off the school-day alarm or the morning routine during a school holiday.
- Change the heating schedule while the children are home.

## Examples

The entity ID below is for the region Midden.

### Wake the children on school days only

```yaml
automation:
  - alias: "School-day wake-up light"
    triggers:
      - trigger: time
        at: "07:00:00"
    conditions:
      - condition: time
        weekday: [mon, tue, wed, thu, fri]
      - condition: state
        entity_id: calendar.school_holidays_midden
        state: "off"
    actions:
      - action: light.turn_on
        target:
          entity_id: light.kids_room
```

## Limitations

- For the autumn and spring holidays, and the second week of the May holiday, the ministry gives only advised dates. Schools may use other dates. Check the dates with your school.
- The calendar shows only the holidays the ministry publishes. Study days and other days off of your school are not included.
- The names of the holidays are in Dutch, as the API gives them.

## Troubleshooting

### Failed to connect

Home Assistant cannot reach `opendata.rijksoverheid.nl`. Check the internet connection of Home Assistant and try again later.

### The calendar is unavailable

The API was not available at the last update. The integration tries again the next day. To try now, reload the entry.

## Removal

1. Go to **Settings** > **Devices & services** and select **Dutch school holidays**.
2. Select the three dots next to the region, and then select **Delete**.
3. Optional: to remove the integration files, go to **Settings** > **Marketplace**, open **Dutch school holidays**, and select **Remove**. Then restart Home Assistant.
