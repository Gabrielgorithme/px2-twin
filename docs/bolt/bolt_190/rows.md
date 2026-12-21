| id | file | row | 154 gr | 190 gr | unit | limit | margin 154 -> 190 | class | basis |
|---|---|---|---|---|---|---|---|---|---|
| H1 | docs/e37_switch/verdicts.md | Tensioner #1 (FE-BOW): S-root peak vs Sy | 441.7 | 389.9 | MPa | 460 | 1.042 -> 1.18 | **TIGHT -> PASS** | x0.8828 on Ts |
| H2 | docs/e37_switch/verdicts.md | Tensioner (TENS-ROOT2), wing at (c): peak vs Sy | 450.8 | 397.9 | MPa | 460 | 1.02 -> 1.156 | **TIGHT -> PASS** | x0.8828 on Ts |
| H3 | docs/e37_switch/verdicts.md | Tensioner (TENS-ROOT2), N4 root at (c): peak vs Sy | 419.4 | 370.2 | MPa | 460 | 1.097 -> 1.243 | **TIGHT -> PASS** | x0.8828 on Ts |
| H4 | docs/e37_switch/verdicts.md | CableKnob thin lip (7075 since CAD-TOUCH): peak at 8 kN M6 preload vs Sy | 359.2 | 348.1 | MPa | 460 | 1.281 -> 1.322 | PASS | preload part 264 MPa fixed, cable part x0.8828 |
| H5 | docs/e37_switch/verdicts.md | LimbClamp blind-bore corner R0.5: max tension vs Sy | 191.7 | 169.2 | MPa | 460 | 2.4 -> 2.719 | PASS | x0.8827 on the axle load |
| H6 | docs/e37_switch/verdicts.md | cam H1 boss root, trial 13: part max vs Sy | 399.7 | 352.8 | MPa | 460 | 1.151 -> 1.304 | PASS | as F1 |
| H7 | docs/e37_switch/verdicts.md | CableKnob M6x16 10.9 screw, 8 kN, arm 3.5 mm: tension + bending margin (AS-SIZE-FE hand) | - | - | margin | - | 0.92 -> 0.92 | FAIL | not re-derived (preload-dominated, E37-SWITCH decision 8); the cable share falls 12 %, so the margin can only rise |
| F1 | docs/e37_switch/verdicts.md | cam H1 boss root, trial 13: fatigue 25 000 cycles, 0 -> max | 399.7 | 352.8 | MPa smax | 338 | 0.846 -> 0.958 | FAIL | x0.9998 on Ts over FE-1212's basis |
| F3 | docs/e37_switch/verdicts.md | Tensioner (TENS-ROOT2), wing at (c), knob 2 mm down the leg: fatigue 25 000 cycles | 442.1 | 390.3 | MPa smax | 338 | 0.764 -> 0.866 | FAIL | x0.8828 on Ts |
| F4 | docs/e37_switch/verdicts.md | Tensioner (TENS-ROOT2), N4 root at (c): fatigue 25 000 cycles | 408.9 | 361 | MPa smax | 338 | 0.827 -> 0.936 | FAIL | x0.8828 on Ts |
| F5 | docs/e37_switch/verdicts.md | Tensioner (TENS-ROOT2), wing at (b): fatigue 25 000 cycles | 319.9 | 282.4 | MPa smax | 338 | 1.057 -> 1.197 | **TIGHT -> PASS** | x0.8828 on Ts |
| F10 | docs/e37_switch/verdicts.md | cam primary post root (AS-SIZE): fatigue 25 000 cycles | 195 | 172.2 | MPa smax | 338 | 1.733 -> 1.963 | PASS | x0.8828 on Ts |
| F6 | docs/e37_switch/verdicts.md | LimbClamp blind-bore corner R0.5: fatigue 25 000 cycles | 191.7 | 169.2 | MPa smax | 338 | 1.764 -> 1.998 | PASS | x0.8827 on the axle load |
| SL-F07a | docs/procurement/SHOPPING_LIST.md + shopping_list.csv | CableKnob M6 screw at the band top 5.83 kN, arm 3.5, torsion kept, 10.9 (BOW-PAPER model) | - | - | margin | - | 1.03 -> 1.116 | **TIGHT -> PASS** | BOW-PAPER's shot Ts 1692.6 N (E37 (c) scaled) x0.8828 |
| SL-F07b | docs/procurement/SHOPPING_LIST.md + shopping_list.csv | same, 12.9 | - | - | margin | - | 1.206 -> 1.306 | PASS | as SL-F07a |
| SL-F07c | docs/procurement/SHOPPING_LIST.md + shopping_list.csv | CableKnob 7075 lip at 5.83 kN (BOW-PAPER model) | - | - | margin | - | 1.189 -> 1.263 | PASS | as SL-F07a |
| SL-P30-Koyo | docs/procurement/SHOPPING_LIST.md + shopping_list.csv | cam bearing HK0608 Koyo static safety C0 1950 N / axle peak | 2038.7 | 1799.6 | N | 1950 | 0.956 -> 1.084 | **FAIL -> TIGHT** | C0 / the twin's axle peak (p2_sized E37 + 73.08 g); Schaeffler asks >= 3 |
| SL-P30-SKF | docs/procurement/SHOPPING_LIST.md + shopping_list.csv | cam bearing HK0608 SKF static safety C0 1730 N / axle peak | 2038.7 | 1799.6 | N | 1730 | 0.849 -> 0.961 | FAIL | C0 / the twin's axle peak (p2_sized E37 + 73.08 g); Schaeffler asks >= 3 |
| SL-P30-INA | docs/procurement/SHOPPING_LIST.md + shopping_list.csv | cam bearing HK0608 INA static safety C0 1650 N / axle peak | 2038.7 | 1799.6 | N | 1650 | 0.809 -> 0.917 | FAIL | C0 / the twin's axle peak (p2_sized E37 + 73.08 g); Schaeffler asks >= 3 |
