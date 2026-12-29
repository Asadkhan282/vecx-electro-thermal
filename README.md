\# VecX Electro-Thermal Control Loop (`v2.0`)



Closed-loop \*\*electro-thermal SPICE co-simulation\*\* for a \*\*1 kW orbital compute blade\*\* (1/10th slice of a 10 kW \*\*VecX\*\* dawn-dusk SSO orbital data center node), built and verified in \*\*InfineonSpiceDE (TITAN engine)\*\* with Python stimulus generation.



High-density AI inference bursts spike silicon die power within milliseconds—orders of magnitude faster than passive spacecraft radiators can respond. This project couples a \*\*3-stage Cauer thermal RC network\*\* and \*\*nonlinear $T^4$ radiative sink\*\* directly to a physical \*\*PT1000 sensor divider → threshold comparator → 5-pin electro-thermal NMOS (`X0`) → 28 V inductive cooling-pump driver\*\* with active liquid-cooling feedback and dynamic power throttling.



\---



\## 1. Verified Results (`Open-Loop` vs. `v2.0 Closed-Loop`)



Simulated over a `10 s` AI-burst stress window (`Stop Time = 10 s`, `Max Step = 5 ms`, `Skip initial bias point computation / UIC`):



| Metric | Open-Loop (no controller) | v2.0 Closed-Loop (`PT1000 + E0 + X0 + G\_cool`) | Result |

| :--- | :--- | :--- | :--- |

| Peak \*\*`V(TJ)`\*\* (die) | `\~375.6 K` (`102.5 °C`) | \*\*`370.9 K` (`97.8 °C`)\*\* | \*\*−4.7 °C peak reduction\*\* |

| Peak \*\*`V(TDRAM)`\*\* (DRAM) | `\~360.7 K` (`87.6 °C`) | \*\*`357.9 K` (`84.8 °C`)\*\* | \*\*−2.8 °C (clamped near `84 °C`)\*\* |

| Peak \*\*`I(L0;NP)`\*\* (pump) | `0 mA` | \*\*`116.8 mA`\*\* (Burst #1) / \*\*`37 mA`\*\* (Burst #2) | Smooth proportional actuation |

| Throttle \*\*`V(V\_THR)`\*\* | None | Active during bursts (`0.5–2.5 s`, `5.5–7.0 s`) | Up to 30% burst reduction |

| TITAN status | `0 errors` | `0 errors` (`\~0.28 s` CPU time) | Verified |



\### Steady-State Equilibrium Anchor (`P = 1,000 W`, `T\_sink = 217.36 K`)

\- \*\*Radiator (`T\_rad`):\*\* `69.0 °C` (`342.15 K`), double-sided $A\_{\\text{eff}} = 1.708\\text{ m}^2$, $\\varepsilon = 0.90$ ($\\varepsilon \\sigma A\_{\\text{eff}} = 8.7165 \\times 10^{-8}\\text{ W/K}^4$)

\- \*\*Cold plate / DRAM (`T\_dram`):\*\* `84.0 °C` (`357.15 K`)

\- \*\*Silicon die (`T\_j`):\*\* `95.0 °C` (`368.15 K`)



\---



\## 2. Waveforms \& Verification



\### Closed-Loop Temperature Clamp (`v2.0`, `GAIN = 15000`)

\[docs/closed\_loop\_v2\_temps.png]

\*`V(TJ)` peaks at \*\*`370.9 K` (`97.8 °C`)\*\*, down `−4.7 °C` from open loop (`375.6 K`). `V(TDRAM)` holds flat near \*\*`357.9 K` (`84.8 °C`)\*\* across both AI inference bursts.\*



\### Autonomous 28 V Cooling-Pump Current (`I(L0;NP)`)

\[docs/pump\_current\_zoom.png]

\*Proportional actuation through 5-pin electro-thermal NMOS `X0`: ramps smoothly to \*\*`116.8 mA`\*\* during Burst #1 (`1.0–2.5 s`) and \*\*`37 mA`\*\* during Burst #2 (`6.2–7.0 s`), returning cleanly to `0 mA` between bursts.\*



\### Full-System Overview (`V(TJ)`, `V(TDRAM)`, `V(V\_THR)`, `I(L0;NP)`)

\[docs/full\_system\_overview.png]

\*Combined transient trace showing die temperature, DRAM cold plate, `0–3.3 V` throttle signal, and pump current over the `10 s` dawn-dusk SSO stress window.\*



\### Engineering Debug Note: Gate-Drive Fix (`GAIN 2000 → 15000`)

\[docs/pump\_debug\_0mA.png]

\*Initial run at `GAIN = 2000` kept `X0` below its gate threshold (`0 mA` pump current). Raising `E0` to `GAIN = 15000` brought the `28 V` pump into proportional conduction without bang-bang chatter.\*



\---



\## 3. Thermal-to-Electrical Mapping



| Thermal Quantity | Electrical Equivalent | Value / Expression | Notes |

| :--- | :--- | :--- | :--- |

| Compute heat $P(t)$ | Current source `G\_load` | `1 A = 1 W` (`250 W` idle, `1,350 W` burst) | 30% max throttle via `V\_thr` |

| Temperature $T$ | Node voltage `V(node)` | `1 V = 1 K` | Avoids offset errors in $T^4$ |

| Die-to-DRAM path | `R\_j\_dram`, `C\_j` | `0.011 K/W`, `2.0 J/K` | $\\tau\_j \\approx 22\\text{ ms}$ (fast thermal shock) |

| DRAM-to-radiator path | `R\_dram\_rad`, `C\_dram` | `0.015 K/W`, `120.0 J/K` | $\\tau\_{\\text{dram}} \\approx 1.8\\text{ s}$ |

| Radiator thermal mass | `C\_rad` | `3,717.0 J/K` | `4.13 kg` Al $\\times 900\\text{ J/(kg}\\cdot\\text{K)}$ |

| Active liquid cooling | `G\_cool` | `33.33 \* LIMIT(I(L0),0,1.2) \* (V(Tdram)-V(Trad))` | Parallel forced-convection path |

| Radiative rejection | `G\_rad` | `8.7165e-8 \* (PWR(V(Trad),4) - PWR(V(Tsink),4))` | Nonlinear space heat sink |



\---



\## 4. Schematic Hardware Stages (`ElectroThermal.ifsch`)



1\. \*\*PT1000 Sensor Divider\*\*

&#x20;  - `V0 = 3.3 V` DC reference → `R0 = 10 kΩ` → sense node \*\*`N2\_1`\*\* → `R1 = 1 GΩ` (dummy placeholder preserving net name `N2\_1` while behavioral `G\_pt1000` drives live PT1000 resistance $R(T) = 1000(1 + 0.00385 \\cdot T\_{^\\circ\\text{C}})$).

&#x20;  - At `84.0 °C` (`357.15 K`): $R\_{\\text{PT1000}} = 1{,}323.4\\,\\Omega \\Rightarrow V(\\text{N2\\\_1}) \\approx \\mathbf{0.386\\text{ V}}$.

2\. \*\*84 °C Threshold Comparator\*\*

&#x20;  - `E0` (`VCVS`, \*\*`GAIN = 15000`\*\*): `+` pin wired to `N2\_1`, `−` pin wired to \*\*`V1 = 0.386 V`\*\* (`84 °C` setpoint).

&#x20;  - Output loaded by `R2 = 10 kΩ` to `GND` and wired directly into `R3`.

3\. \*\*28 V Spacecraft Cooling-Pump Power Stage\*\*

&#x20;  - `R3 = 10 Ω` gate resistor driving \*\*`X0`\*\* (`NMOS - 5 pins`, electro-thermal model).

&#x20;  - `X0` Source → `GND`; `Tcase` → `V3 = 84 V` (`84 °C` cold-plate reference); `Tj` monitor stub.

&#x20;  - `X0` Drain → `L0 = 10 mH` in series with `R4 = 28 Ω` (`1 A` / `28 W` rated pump) up to \*\*`V2 = 28 V DC`\*\* bus.

&#x20;  - Freewheeling flyback diode \*\*`X1`\*\* (`IS = 1.0e-14`, `N = 1.0`, `TT = 0.0`, `RS = 1.0 Ω`) in parallel across `R4 + L0`, cathode bar pointing \*\*UP\*\* to `28 V`.



\---



\## 5. InfineonSpiceDE `Additional Netlist Commands`



```spice

\* VecX 1 kW v2.0 Closed-Loop + Active Liquid Cooling

V\_req P\_req 0 PWL(0 1000 0.5 1000 0.505 1350 2.5 1350 2.505 250 4 250 4.005 1300 7 1300 7.005 1000 10 1000)

G\_load 0 Tj VALUE={V(P\_req)\*(1-0.30\*(V(V\_thr)/3.3))}

V\_sink Tsink 0 PWL(0 217.36 2 217.36 6 245 10 235)

R\_j\_dram Tj Tdram 0.011

C\_j Tj 0 2.0 IC=368.15

R\_dram\_rad Tdram Trad 0.015

C\_dram Tdram 0 120.0 IC=357.15

C\_rad Trad 0 3717.0 IC=342.15

G\_rad Trad 0 VALUE={8.7165e-8\*(PWR(V(Trad),4)-PWR(V(Tsink),4))}

G\_pt1000 N2\_1 0 VALUE={V(N2\_1)/(1000\*(1+0.00385\*(V(Tdram)-273.15)))}

V\_th Vth\_ref 0 0.386

E\_cmp V\_thr 0 VALUE={LIMIT(1.65+2000\*(V(N2\_1)-V(Vth\_ref)),0,3.3)}

G\_cool Tdram Trad VALUE={33.33\*LIMIT(I(L0),0,1.2)\*(V(Tdram)-V(Trad))}

