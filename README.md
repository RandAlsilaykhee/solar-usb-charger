# Solar USB Charger

A small off-grid charger. Two solar panels charge a single 18650 lithium-ion cell, and a boost converter turns the cell's 3.0–4.2 V into a regulated 5 V USB output. It works with no wall power. The panels charge the cell during the day, and the cell powers the USB port at any time.

![Block diagram](block-diagram.png)

## How it works

1. **Solar input.** Two 3 V panels in series give about 6 V.
2. **Reverse protection.** A 1N5819 Schottky diode stops the battery from draining back through the panels at night. It drops about 0.3 V, which leaves roughly 5.7 V for the charger.
3. **Charging.** A TP4056 module charges the cell using constant current, then constant voltage up to 4.2 V. The module's protection chip cuts the cell off if it is overcharged, over-discharged (below about 3.0 V), or shorted.
4. **Storage.** One 18650 cell: 3.7 V nominal, 3000 mAh, about 11 Wh.
5. **Output.** An MT3608 boost converter steps the cell voltage up to 5 V for USB. Set the output with the trim pot before you connect anything.

## Parts

| Part | Notes |
|---|---|
| 2 x 3 V solar panels | wired in series |
| 1N5819 Schottky diode | 40 V, 1 A |
| TP4056 charger module | use the version with OUT+ / OUT− pins (it has battery protection built in) |
| 18650 Li-ion cell + holder | single cell only |
| MT3608 boost module | set to 5.0 V |
| USB-A female connector | |

Target cost was under $30.

## Wiring

| From | To |
|---|---|
| Panel 1 (−) | Panel 2 (+) |
| Panel 1 (+) | 1N5819 anode |
| 1N5819 cathode (the end with the band) | TP4056 IN+ |
| Panel 2 (−) | TP4056 IN− |
| TP4056 B+ / B− | 18650 (+) / (−) |
| TP4056 OUT+ / OUT− | MT3608 IN+ / IN− |
| MT3608 OUT+ / OUT− | USB VBUS / GND |

![Schematic](schematic.png)

## Power budget

`power_budget.py` estimates charge time, runtime, and battery current for a given set of parts. It needs only plain Python 3.

```
python power_budget.py
python power_budget.py --panel-watts 1.5 --load-amps 0.5
```

With two 1 W panels, a 3000 mAh cell, and a 5 V / 1 A load:

| | |
|---|---|
| Charge current from the panels | about 0.35 A |
| Charge time, empty to full, full sun | about 10 h |
| Runtime at 5 V / 1 A | about 1.9 h |
| Energy delivered at the USB port | about 9.4 Wh (about 1900 mAh at 5 V) |
| Current drawn from the cell | 1.4–2.0 A |

These are estimates from the part ratings, not measurements.

## Design notes

- **One cell, one charger.** The TP4056 is made for a single Li-ion cell. That is why the design uses one 18650 and not a multi-cell pack. A 3-cell pack would need a 3S BMS and a higher input voltage (see the alternatives below).
- **Output sized to the cell.** The MT3608 could go much higher than 5 V, but all the power comes from one 3.7 V cell. At 5 V / 1 A the cell supplies 1.4–2.0 A, which is comfortable for a good 18650 and well inside the TP4056 module's protection limit. Higher voltages or currents would push the cell too hard, so the output is fixed at 5 V for USB.
- **Panel voltage.** The TP4056 accepts 4.5–8 V. Two 3 V panels in series give about 6 V, or about 5.7 V after the diode, which sits in the middle of that range. Panels should be chosen so their open-circuit voltage in full sun stays below 8 V. Measure it with a meter before connecting.
- **Diode orientation.** The 1N5819's band (cathode) faces the TP4056. Current can flow from the panels into the charger but not back out of the battery at night.
- **Heat.** The TP4056 is a linear charger, so the voltage difference between the panels and the cell turns into heat (about 0.7 W at 0.35 A). The MT3608 also gets warm near 1 A, so leave some air around both modules.

## Alternatives considered

| Option | Why it wasn't chosen |
|---|---|
| 3-cell pack with a 3S BMS and four panels | true 9–12 V output, but costs more, has more parts, and is bigger |
| Solar + USB dual-input charger | can charge from the wall too, but the input switching adds complexity |
| MPPT charge controller | gets 20–30% more from the panels, but costs more and only pays off with bigger panels |

## Possible improvements

- a small voltmeter or LED bar to show the battery level
- a USB input so it can also charge from the wall
- an enclosure, and a fuse on the battery lead
