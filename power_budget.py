"""
Power budget for the solar USB charger.

Rough estimates of charge time, runtime and current draw for the design:
2 solar panels in series -> 1N5819 diode -> TP4056 -> 18650 cell -> MT3608 -> 5 V USB

These are first-order estimates for sizing, not measurements. Change the
numbers below (or pass them on the command line) to match your own parts.

Run:
    python power_budget.py
    python power_budget.py --panel-watts 1.5 --load-amps 0.5
"""

import argparse


def estimate(panel_watts, panels, panel_volts, battery_mah, load_volts, load_amps,
             boost_eff, diode_drop=0.3, cell_nominal=3.7, cell_max=4.2,
             tp4056_max_amps=1.0, tp4056_vin_min=4.5, tp4056_vin_max=8.0):
    results = {}

    # Input stage
    v_string = panels * panel_volts              # series connection
    v_in = v_string - diode_drop                 # after the Schottky diode
    p_in = panels * panel_watts                  # best case, full sun
    results["panel string voltage (V)"] = v_string
    results["TP4056 input voltage (V)"] = v_in
    results["TP4056 input in range"] = tp4056_vin_min <= v_in <= tp4056_vin_max

    # Charging stage. The TP4056 is a linear charger: input current is about
    # equal to the charge current, and the extra voltage is lost as heat.
    i_charge = min(p_in / v_in, tp4056_max_amps)
    results["charge current (A)"] = i_charge
    results["charger efficiency at 3.7 V"] = cell_nominal / v_in
    results["TP4056 heat at 3.7 V (W)"] = (v_in - cell_nominal) * i_charge

    # Constant-current phase does most of the work; add about 20% for the
    # constant-voltage taper near 4.2 V.
    hours_cc = (battery_mah / 1000) / i_charge
    results["charge time, empty to full (h)"] = hours_cc * 1.2

    # Storage
    energy_wh = battery_mah / 1000 * cell_nominal
    results["battery energy (Wh)"] = energy_wh

    # Output stage
    p_out = load_volts * load_amps
    p_batt = p_out / boost_eff
    results["output power (W)"] = p_out
    results["battery current, full cell 4.2 V (A)"] = p_batt / cell_max
    results["battery current, low cell 3.0 V (A)"] = p_batt / 3.0
    results["runtime at this load (h)"] = energy_wh / p_batt
    results["energy delivered at output (Wh)"] = energy_wh * boost_eff
    results["capacity at output voltage (mAh)"] = energy_wh * boost_eff / load_volts * 1000

    return results


def main():
    p = argparse.ArgumentParser(description="Solar USB charger power budget")
    p.add_argument("--panel-watts", type=float, default=1.0, help="rated power of one panel (W)")
    p.add_argument("--panels", type=int, default=2, help="number of panels in series")
    p.add_argument("--panel-volts", type=float, default=3.0, help="rated voltage of one panel (V)")
    p.add_argument("--battery-mah", type=float, default=3000, help="18650 capacity (mAh)")
    p.add_argument("--load-volts", type=float, default=5.0, help="boost output voltage (V)")
    p.add_argument("--load-amps", type=float, default=1.0, help="load current (A)")
    p.add_argument("--boost-eff", type=float, default=0.85, help="MT3608 efficiency (0-1)")
    a = p.parse_args()

    r = estimate(a.panel_watts, a.panels, a.panel_volts, a.battery_mah,
                 a.load_volts, a.load_amps, a.boost_eff)

    print("Solar USB charger - power budget")
    print("-" * 48)
    for key, value in r.items():
        if isinstance(value, bool):
            text = "yes" if value else "NO - check panel voltage"
        else:
            text = "{:.2f}".format(value)
        print("{:<40}{:>8}".format(key, text))


if __name__ == "__main__":
    main()
