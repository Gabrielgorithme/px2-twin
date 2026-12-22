# HMPE stiffness at shot speed: the sources behind the factor

**Factor on the cord's EA for a dry fire: 1.15, band 1.04 to 1.25. Label: `assumed (sourced)`.** It is fibre and yarn
data applied to a twisted cord. No published value for a bowstring, waxed cord or Dynaflight 97 was found.

It applies to EA values built on the fibre modulus 113-116 GPa, as the band 140-272 kN is
(`run2_state/STRING_EA_2026-12-10.md` section 2). The model's cord strain rate in the dry fire's loading is 8 to 25 1/s
(`strain_rate_per_s` in `ea_load.json`, 10 to 90 % of the peak, simulated).

| source | what was tested | quoted values | ratio |
|---|---|---|---|
| S1 Russell, Kandan (Karthikeyan in the journal), Deshpande, Fleck 2013, *Int. J. Impact Eng.* 60, 1-9, <https://www.fleckmech.org/papers/294.pdf> | Dyneema SK76 yarn, 1e-4 to 1e3 1/s, strain on the gauge length | Fig. 8d, read off the plot (about +-1 GPa): 93 GPa at 1e-4, 115 at 1e-3, 128 at 1e-2, 131 from 0.1 to 1e3 1/s. Text: above 1e-1 1/s "the curves collapse onto each other"; below 1e-2 1/s creep gives "a drop in modulus" | 131/115 = **1.14** from 1e-3; 1.02 from 1e-2; 1.41 from 1e-4 |
| S2 Zhou, Pellegrino, Heisserer, Duke, Curtis, Morton, Petrinic, Tagarielli 2019, *Proc. R. Soc. A* 475:20190310, <https://pmc.ncbi.nlm.nih.gov/articles/PMC6784402/> | Dyneema SK75 yarn (the cord's own fibre) in adhesive, 1e-4 to 209 1/s | Table 1: 112 GPa at 1e-4, 117 at 1e-3; 122 at 72, 135 at 76, 135 at 129, 146 at 204, 160 at 209 1/s. Table 2: E = 129 x rate^0.016 GPa | fit at 15 1/s over the 117 at 1e-3: 134.7/117 = **1.15**; single tests 122/117 = 1.04 to 146/117 = 1.25, one at 1.37 (209 1/s, 10x the shot's rate) |
| S3 Weerasooriya, Sanborn 2024, ARL-TR-9874, <https://arl.devcom.army.mil/wp-content/uploads/sites/3/ARL-TR-9874.pdf> | Dyneema SK76 single fibre, vibration at 1 % mean strain, 0.5 % amplitude (about 0.3 to 3 1/s) | Table 2, storage modulus 15 881 043 at 10 Hz, 16 749 754 at 100 Hz (printed as MPa, a unit slip: as psi they are 109 and 115 GPa. Only the ratio is used; at 150 Hz and above the loss modulus is negative, not used) | +5.5 % per decade; carried over the 4 decades from 1e-3 to 15 1/s: 1.25 (extrapolated) |
| S4 Davies, Reaud, Dussud, Woerther 2011, *Ocean Eng.* 38, 2208-2214, <https://archimer.ifremer.fr/doc/00054/16573/14069.pdf> | HMPE braided rope, 50 t, bedded in | Table 3: 201-210 kN/% in slow quasi-static cycles against 292 kN/% in the last bedding-in cycles, both between 10 and 30 % of break (bedding-in 0.025 %/s = 2.5e-4 1/s) | 1.42, all of it below 1e-3 1/s |

S1 and S2 are independent laboratories, fibre lots and methods, and give the nominal value. Zhou, Heisserer and
Tagarielli 2021 (*Polymer* 225) covers temperature too; its numbers are still not readable here.

How the band is set:
- **Nominal 1.15**: S1 1.14 and S2 1.15, from the rate where both measure the 113-116 GPa the band rests on (1e-3 1/s).
- **Low 1.04**: S2's softest fast test. S1 gives 1.02 if the data-sheet modulus was taken at 1e-2 1/s; its test rate was
  not found.
- **High 1.25**: S3's slope carried down to 1e-3, and S2's test at 204 1/s.
- **S4 is not in the band.** Its 1.42 sits below 1e-3 1/s, where S1 shows the same thing (1.41 between 1e-4 and 0.1 1/s):
  it is creep in the slow test, not extra stiffness in the fast one. It matters for a home test: an EA measured with
  dead weights over minutes (1e-5 to 1e-4 1/s) needs about **1.4**, not 1.15, to reach shot speed.
- Rate effects of the cord itself (strands bedding, wax) have no source.

STRING_EA_2026-12-10's "+0 to +15 %, assumed" becomes 1.04 to 1.25: its old top is now the middle.

## What the fibre allows (derived, assumed inputs)
A strand of perfectly straight, equally loaded fibres at 5 % wax is 24.5 kN (STRING_EA section 2), or 320 kN in the
twin's EA (x 13.08). At shot speed that is 369 kN (x 1.15), at most 400 kN (x 1.25). No Dynaflight 97 cord of this
strand count can be stiffer. EA 1200 kN is three times that ceiling.
