# gen_vecx_stimulus.py
# Generates InfineonSpice PWL files for a 1 kW VecX orbital compute blade
# Units in SPICE: Voltage = Kelvin (K), Current = Watts (W), Time = seconds (s)

def write_pwl(filename, points):
    """Writes (time_s, value) pairs as a space-separated SPICE PWL file."""
    with open(filename, "w", encoding="utf-8") as f:
        for t, val in points:
            f.write(f"{t:.6f} {val:.4f}\n")
    print(f"Wrote {len(points)} points -> {filename}")

# 1. Compute power profile P_load(t) in Watts (1 A = 1 W in SPICE)
# Window: 0 to 10.0 s (captures ms-scale thermal shock + cold-plate response)
p_load_points = [
    (0.000,  1000.0),   # Start at steady-state nominal 1 kW
    (0.500,  1000.0),
    (0.505,  1350.0),   # 5 ms edge: AI inference burst (+35% overload)
    (2.500,  1350.0),   # Hold burst for 2.0 s (tests fast throttle!)
    (2.505,  250.0),    # Sudden drop to idle
    (4.000,  250.0),
    (4.005,  1300.0),   # Second burst while sink is warming
    (7.000,  1300.0),
    (7.005,  1000.0),   # Return to nominal
    (10.000, 1000.0),
]

# 2. Effective orbital sink temperature T_sink(t) in Kelvin (1 V = 1 K)
# Drifts from baseline 217.36 K (-55.8 C) to warm SSO peak 245.0 K (-28.2 C)
t_sink_points = [
    (0.000,  217.36),
    (2.000,  217.36),
    (6.000,  245.00),   # Warm solar/albedo glint reducing radiator delta-T^4
    (10.000, 235.00),
]

if __name__ == "__main__":
    write_pwl("vecx_p_load.pwl", p_load_points)
    write_pwl("vecx_t_sink.pwl", t_sink_points)
    print("\nQuick sanity check:")
    print(f"  Peak load: {max(v for _, v in p_load_points):.0f} W")
    print(f"  Sink range: {min(v for _, v in t_sink_points):.2f} K to {max(v for _, v in t_sink_points):.2f} K")