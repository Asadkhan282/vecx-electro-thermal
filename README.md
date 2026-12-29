# VecX Electro-Thermal Control Loop (v2.0)

[https://img.shields.io/badge/Simulator-InfineonSpiceDE%20(TITAN]-0A8276?style=flat-square)
[https://img.shields.io/badge/Stimulus-Python%20PWL-3776AB?style=flat-square]
[https://img.shields.io/badge/Verification-0%20Errors%20%7C%20v2.0-success?style=flat-square]

Closed-loop **electro-thermal SPICE co-simulation** for a **1 kW orbital compute blade** (1/10th slice of a 10 kW **VecX** dawn-dusk SSO orbital data center node), built and verified in **InfineonSpiceDE (TITAN engine)** with Python stimulus generation.

High-density AI inference bursts spike silicon die power within milliseconds—orders of magnitude faster than passive spacecraft radiators can respond. This design couples a **3-stage Cauer thermal RC network** and **nonlinear T⁴ radiative sink** directly to a physical **PT1000 sensor divider → threshold comparator → 5-pin electro-thermal NMOS (X0) → 28 V inductive cooling-pump driver** with active liquid-cooling feedback and dynamic power throttling.

---

## Key Results (Open-Loop vs. v2.0 Closed-Loop)

Simulated over a `10 s` AI-burst stress window (`Stop Time = 10 s`, `Max Step = 5 ms`, `Skip initial bias point computation / UIC`):

| Metric | Open-Loop (no controller) | v2.0 Closed-Loop (`PT1000 + E0 + X0 + G_cool`) | Improvement |
| :--- | :--- | :--- | :--- |
| Peak **`V(TJ)`** (die) | ~375.6 K (102.5 °C) | **370.9 K (97.8 °C)** | **−4.7 °C peak reduction** |
| Peak **`V(TDRAM)`** (DRAM) | ~360.7 K (87.6 °C) | **357.9 K (84.8 °C)** | **−2.8 °C (clamped near 84 °C)** |
| Peak **`I(L0;NP)`** (pump) | 0 mA | **116.8 mA** (Burst #1) / **37 mA** (Burst #2) | Smooth proportional actuation |
| Throttle **`V(V_THR)`** | None | Active (0.5–2.5 s, 5.5–7.0 s) | Up to 30% burst reduction |
| TITAN status | 0 errors | **0 errors (~0.28 s CPU time)** | Verified |

**Steady-State Anchor (`P = 1,000 W`, `T_sink = 217.36 K`):**
- **Radiator (`T_rad`):** `69.0 °C` (`342.15 K`), double-sided `A_eff = 1.708 m²`, `ε = 0.90` (`ε·σ·A_eff = 8.7165e-8 W/K⁴`)
- **Cold plate / DRAM (`T_dram`):** `84.0 °C` (`357.15 K`)
- **Silicon die (`T_j`):** `95.0 °C` (`368.15 K`)

---

## Waveforms & Verification

### 1. Closed-Loop Temperature Clamp (`v2.0`, `GAIN = 15000`)
[docs/closed_loop_v2_temps.png]

`V(TJ)` peaks at **370.9 K (97.8 °C)**, down **−4.7 °C** from open loop (`375.6 K`). `V(TDRAM)` holds flat near **357.9 K (84.8 °C)** across both AI inference bursts.

### 2. Autonomous 28 V Cooling-Pump Current (`I(L0;NP)`)
[docs/pump_current_zoom.png]

Proportional actuation through 5-pin electro-thermal NMOS `X0`: ramps smoothly to **116.8 mA** during Burst #1 (`1.0–2.5 s`) and **37 mA** during Burst #2 (`6.2–7.0 s`), returning cleanly to `0 mA` between bursts.

### 3. Full-System Overview (`V(TJ)`, `V(TDRAM)`, `V(V_THR)`, `I(L0;NP)`)
[docs/full_system_overview.png]

Combined transient trace showing die temperature, DRAM cold plate, `0–3.3 V` throttle signal, and pump current over the `10 s` dawn-dusk SSO stress window.

### 4. Engineering Debug Trace: Gate-Drive Fix (`GAIN 2000 → 15000`)
[docs/pump_debug_0mA.png]

Initial run at `GAIN = 2000` kept `X0` below its gate threshold (`0 mA` pump current). Raising `E0` to `GAIN = 15000` brought the `28 V` pump into proportional conduction without bang-bang chatter.

---

## Thermal-to-Electrical Mapping

| Thermal Quantity | Electrical Equivalent | Value / Expression | Notes |
| :--- | :--- | :--- | :--- |
| Compute heat `P(t)` | Current source `G_load` | `1 A = 1 W` (250–1,350 W) | 30% max throttle via `V_thr` |
| Temperature `T` | Node voltage `V(node)` | `1 V = 1 K` | Avoids offset errors in `T⁴` |
| Die-to-DRAM path | `R_j_dram`, `C_j` | `0.011 K/W`, `2.0 J/K` | `τ_j ≈ 22 ms` (fast thermal shock) |
| DRAM-to-radiator path | `R_dram_rad`, `C_dram` | `0.015 K/W`, `120.0 J/K` | `τ_dram ≈ 1.8 s` |
| Radiator thermal mass | `C_rad` | `3,717.0 J/K` | `4.13 kg` Al × `900 J/(kg·K)` |
| Active liquid cooling | `G_cool` | `33.33 * LIMIT(I(L0),0,1.2) * (V(Tdram)-V(Trad))` | Parallel forced-convection path |
| Radiative rejection | `G_rad` | `8.7165e-8 * (PWR(V(Trad),4) - PWR(V(Tsink),4))` | Nonlinear space heat sink |

---

## Schematic Hardware Stages (`ElectroThermal.ifsch`)

1. **PT1000 Sensor Divider:** `V0 = 3.3 V` → `R0 = 10 kΩ` → sense node **`N2_1`** → `R1 = 1 GΩ` (dummy preserving `N2_1` while `G_pt1000` applies live PT1000 resistance `1000 * (1 + 0.00385 * T_°C)`). At `84.0 °C`: `R = 1,323.4 Ω`, `V(N2_1) ≈ 0.386 V`.
2. **84 °C Threshold Comparator:** `E0` (`VCVS`, **`GAIN = 15000`**) comparing `N2_1` (`+`) against **`V1 = 0.386 V`** (`−`), loaded by `R2 = 10 kΩ` to `GND` and wired directly into `R3`.
3. **28 V Cooling-Pump Power Stage:** `R3 = 10 Ω` gate resistor driving **`X0`** (`NMOS - 5 pins`, `Tcase` tied to `V3 = 84 V`, `Tj` monitor stub). Drain drives `L0 = 10 mH` + `R4 = 28 Ω` (`1 A / 28 W` rated pump) on **`V2 = 28 V DC`**, protected by flyback diode **`X1`** (cathode bar pointing **UP**).

---

## InfineonSpiceDE `Additional Netlist Commands`

```spice
* VecX 1 kW v2.0 Closed-Loop + Active Liquid Cooling
V_req P_req 0 PWL(0 1000 0.5 1000 0.505 1350 2.5 1350 2.505 250 4 250 4.005 1300 7 1300 7.005 1000 10 1000)
G_load 0 Tj VALUE={V(P_req)*(1-0.30*(V(V_thr)/3.3))}
V_sink Tsink 0 PWL(0 217.36 2 217.36 6 245 10 235)
R_j_dram Tj Tdram 0.011
C_j Tj 0 2.0 IC=368.15
R_dram_rad Tdram Trad 0.015
C_dram Tdram 0 120.0 IC=357.15
C_rad Trad 0 3717.0 IC=342.15
G_rad Trad 0 VALUE={8.7165e-8*(PWR(V(Trad),4)-PWR(V(Tsink),4))}
G_pt1000 N2_1 0 VALUE={V(N2_1)/(1000*(1+0.00385*(V(Tdram)-273.15)))}
V_th Vth_ref 0 0.386
E_cmp V_thr 0 VALUE={LIMIT(1.65+2000*(V(N2_1)-V(Vth_ref)),0,3.3)}
G_cool Tdram Trad VALUE={33.33*LIMIT(I(L0),0,1.2)*(V(Tdram)-V(Trad))}
```

---

## Reproduce

1. Run `python gen_vecx_stimulus.py` to generate `vecx_p_load.pwl` and `vecx_t_sink.pwl`.
2. Open `ElectroThermal.ifsch` in **InfineonSpiceDE**, set **Transient** (`Stop Time = 10`, `Max Step = 5m`, check **`Skip initial bias point computation`**), paste the netlist block above into **`Additional Netlist Commands`**, and click **Play**.
3. In **InfineonSpiceWV**, plot `V(TJ)` / `V(TDRAM)` together, and plot `V(V_THR)` and `I(L0;NP)` separately (`in new X Plot`).

---

## Roadmap (`v2.1+`)

- Dedicated `12 V` gate-driver stage to push `I(L0;NP)` to full `1.0 A` (`28 W`) pump saturation.
- `±1 °C` Schmitt-trigger hysteresis (`85 °C` ON / `83 °C` OFF) around `E0`.
- Cold-case eclipse survival heater branch (`T_sink = 150 K`).
- Swap `X0` for a downloaded **Infineon OptiMOS / Rad-Hard GaN** model and run `−55 °C` to `+125 °C` corners.
