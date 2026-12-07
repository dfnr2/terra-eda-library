# jfet: classic through-hole JFETs

**Date:** 2026-12-02
**Status:** Done. 35 rows; see Results.
**Scope:** a new `jfet` table holding the through-hole JFETs that show up on most
schematics: the 2N3819 / 2N5457-59 / 2N5484-86 / J201 / J202 / J310 / 2N4416A
amplifier parts, the J111-J113 and 2N4391-93 switches, and the 2N5460-62 and
J175-J177 P-channel parts. TO-92 only, except the metal cans 2N4391-93 (TO-18) and
2N4416A (TO-72), which only come that way.

A follow-up added the Linear Systems LSK170A-D low-noise audio parts, and five
obsolete parts that existing designs still use: MPF102, BF245A, BF245B, BF245C and
2N3820. The obsolete parts are stored with `lifecycle_status` 'Obsolete'.

## Schema

`jfet` shares type `transistors` with `bjt` and `mosfet`
(`db/schema/types/transistors.sql`). In `table_map.json` it has `tier_default` 2 and
`dump_priority_default` 1, with no sim fields. It has a `PAIRS` entry in
`tests/test_schema_consolidation.py`. Two columns were added to the fragment; both are
NULL for every `bjt` and `mosfet` row:

| Column | Holds |
|---|---|
| `idss` | zero-gate-voltage drain current, as a range with its condition, e.g. `2-20mA @ VDS=15V`. Switch parts whose sheets give only a minimum read `20mA min @ VDS=15V` |
| `vgs_off` | gate-source cutoff voltage, as a range with its condition, e.g. `-0.5 to -6V @ VDS=15V, ID=10nA`. A sheet that gives only a maximum reads `-8V max @ ...` |

The existing columns are used like this:

| Column | JFET use |
|---|---|
| `transistor_type` | `njfet` or `pjfet` |
| `v_ce_ds_max` | labelled `VDS` (Central, where it rates VDS) or `VDG` (Central's P-channel parts; InterFET's single "reverse gate-source and gate-drain" rating, VRGS) |
| `i_c_d_max` | NULL for every row: no sheet rates a drain current. The forward gate current is not used |
| `power_dissipation`, `temp_junction_max` | as the sheet gives them; Pd is at Ta = 25 C |
| `rds_on` | J111-J113, 2N4391-93 and J175-J177, the switch parts whose sheets give rDS(on) |
| `hfe_typ`, `vgs_th`, `transition_freq` | NULL |

Forward transconductance (gfs or |yfs|) goes in the description with its condition.

**Signs:** `vgs_off` is negative for N-channel and positive for P-channel. `idss` is a
magnitude. Test conditions carry the channel's sign, so P-channel rows read
`VDS=-15V` even where Central prints magnitudes.

`make schema` rewrote only `bjt_0_schema.sql` and `mosfet_0_schema.sql` and wrote the
new `jfet_0_schema.sql`. The bjt and mosfet generators name their columns, so they
were unaffected; both tables still rebuild (59 and 25 rows).

## Generator

| File | Role |
|---|---|
| `db/tables/jfet/run_310_th_jfets.py` | the 23 parts as `Part(...)` records transcribed from their sheets |
| `db/tables/jfet/_jfet.py` | `Part` record, row builder, symbol/pinout/footprint check, writer |

Each row has `source=NULL`, `dump_priority=0` and `tier=2`. Each INSERT names its
columns. `unique_id` is `<Manufacturer>-<MPN>` (`InterFET-J201`,
`Central-2N5457-PBFREE`), and a duplicate stops the build. `value` is the bare type
number (`2N5457`, `J201`).

`sim_device` is `NJFET`/`PJFET` and `sim_pins` maps the leads in data-sheet order onto
ngspice's D/G/S (`1=S 2=D 3=G`), as the bjt rows do. That gives KiCad's built-in
generic JFET model, not a fitted one. 2N4416A has no sim fields, because its case lead
has no model terminal.

## Sources

The order of preference was:

1. One maker per family where one maker has the whole family.
2. A maker whose site lists the part as current.
3. InterFET before Central.

onsemi turned out to have nothing current (see Not added). It supplies only the
obsolete MPF102 and BF245x rows. Linear Systems' site was unreachable (see Fetching);
the LSK170 sheet was supplied by Dave. CERN data was not used for anything.

| Maker | Parts | Data sheet |
|---|---|---|
| Central | 2N3819 | `central/2n3819.pdf` (R1, 9 Jan 2014) |
| Central | 2N5457, 2N5458, 2N5459 | `central/2n5457-2n5459.pdf` (R1, 6 Mar 2014) |
| Central | 2N5460, 2N5461, 2N5462 | `central/2n5460-2n5462.pdf` (R1, 25 Jan 2016) |
| InterFET | 2N5484, 2N5485, 2N5486 | `interfet/2n5484-2n5485-2n5486.pdf` (IF35032.R00, Dec 2018) |
| InterFET | J201, J202 | `interfet/j201-j202.pdf` (IF35018.R00, Jun 2019) |
| InterFET | J310 | `interfet/j308-j309-j310.pdf` (IF35045.R00, Jun 2019) |
| InterFET | 2N4416A | `interfet/2n4416-2n4416a.pdf` (IF35031.R00, Dec 2018) |
| InterFET | J111, J112, J113 | `interfet/j111-j112-j113a.pdf` (IF35064.R00, Jun 2019) |
| InterFET | 2N4391, 2N4392, 2N4393 | `interfet/2n4391-2n4392-2n4393.pdf` (IF35060.R00, Dec 2018) |
| InterFET | J175 | `interfet/j174-j175.pdf` (IF35088.R00, Jun 2019) |
| InterFET | J176, J177 | `interfet/j176-j177.pdf` (IF35089 Rev A01, Nov 2023) |
| Linear Systems | LSK170A, LSK170B, LSK170C, LSK170D | `linear-systems/lsk170.pdf` (Doc 201110, Rev A22, 19 Nov 2019; supplied by Dave, renamed from `LSK170SeriesDSRevA22.pdf`) |
| onsemi (obsolete) | MPF102 | `onsemi/mpf102-d.pdf` (MPF102/D Rev. 3, Jan 2006) |
| onsemi (obsolete) | BF245A, BF245B, BF245C | `onsemi/bf245a-d.pdf` (BF245A/D Rev. 0, Jun 2001) |
| Central (obsolete) | 2N3820 | `central/2n3820.pdf` (Central sheet with PDN01101 Rev 001 appended; PDF dated Dec 2022) |

`datasheets/interfet/` and `datasheets/linear-systems/` are new directories.

**Ordering codes.** Each part uses one MPN, the plain bulk code with straight leads
(`TO-92_Inline`).

- **InterFET:** the bare type number (`J201`, `2N4391`). Not used: `SMP...` (SOT-23),
  `...TR` (reel), `...COT`/`...CFT` (die), `J176TB`/`J177TB` (ammo), the `A` grades
  of J111-J113, and the `PN4391-93`/`PN4416` TO-92 versions of the cans.
- **Central:** `<type> PBFREE`, the Pb-free bulk code; the sheets say to add
  " PBFREE" to the type number. 2N3820 uses the bare `2N3820`, the code listed in
  Central's PDN01101.
- **Linear Systems:** the sheet's standard part call-out, `LSK170x TO-92 3L RoHS`
  (x = A..D). The SOT-23 and SOT-89 call-outs and the `SELxxxx` custom selections are
  not used.
- **onsemi (obsolete):** `MPF102G`, the Pb-free code that replaced plain `MPF102`.
  Both are listed in the sheet's ordering table and both are Obsolete. `BF245A`,
  `BF245B` and `BF245C` are the bare codes from the sheet.

**Choices between makers.**

- **2N3819:** both InterFET and Central list it. Central's lead order (D-G-S) matches
  the stock `Transistor_FET:2N3819` symbol, so Central was used and the row gets the
  part symbol.
- **2N5457-59:** InterFET has a 2N5457 sheet but none for 2N5458/2N5459, so the
  family came from Central.
- **2N5484-86:** Central's parametric search lists 2N5485/2N5486 but not a TO-92
  2N5484, so the family came from InterFET.
- **J201/J202:** Central makes J201 only, so both came from InterFET's single sheet.
- **2N5460-62:** both makers have the family; Central's parametric search lists all
  three as current, while InterFET's status could not be read (see Lifecycle).
- **J111-J113:** onsemi also lists the bulk J111, J112 and J113 as Active. InterFET was
  preferred: its sheet numbers the pins, while onsemi's only draws them.
- **2N4391-93, 2N4416A:** both makers have them with identical pinouts; InterFET was
  used.
- **J175-J177:** onsemi has J175 at "Last Shipments" and J176 at "Active, Not
  Recommended", and no J177. Its J175/D Rev. 3 (Jan 2026) has already dropped J175.
  InterFET has all three on current sheets, so InterFET was used.

## Symbols and footprints

All footprints are stock: `Package_TO_SOT_THT:TO-92_Inline`, `TO-18-3` and `TO-72-4`.

| Lead order (pin 1-2-3) | Parts | Symbol |
|---|---|---|
| D-G-S | 2N3819 (Central) | `Transistor_FET:2N3819` (extends `BF244A`, pins D-G-S) |
| D-G-S | LSK170A-D (Linear Systems) | `Device:Q_NJFET_DGS` |
| D-G-S | 2N3820 (Central) | `Device:Q_PJFET_DGS` |
| D-S-G | 2N5457-59 (Central); MPF102 (onsemi, case 29-11 style 5) | `Device:Q_NJFET_DSG` |
| D-S-G | 2N5460-62 (Central) | `Device:Q_PJFET_DSG` |
| G-S-D | BF245A/B/C (onsemi, case 29-11 style 23) | `Transistor_FET:BF245A`, `BF245B`, `BF245C` (pins G-S-D, matching the sheet) |
| S-D-G | 2N5484-86, J201, J202, J310, J111-J113 (InterFET TO-92); 2N4391-93 (TO-18, lead 3 is gate and case) | `Device:Q_NJFET_SDG` |
| S-G-D | J175, J176, J177 (InterFET) | `Device:Q_PJFET_SGD` |
| S-D-G-case | 2N4416A (TO-72, lead 4 is the case) | `terra_symbols_jfet:Q_NJFET_SDG_Case` (new) |

**The custom symbol.** KiCad 10 has no JFET symbol with a case pin. So the new
`kicad_symbols/terra_symbols_jfet.kicad_sym` adds `Q_NJFET_SDG_Case`. It is
`Device:Q_NJFET_SDG` drawn unchanged, plus pin 4 "Case" (passive), which leaves the
body at the lower left. `make lib-tables` registered the library in
`kicad_symbols/sym-lib-table`.

**Pinout check.** At generation time, `_jfet.rows()` does the following:

1. It parses `Device`, `Transistor_FET` and `terra_symbols_jfet` (resolving
   `extends`).
2. It holds each part's data-sheet lead order to its symbol's pin names, pin by pin.
3. It checks the symbol draws the part's channel.
4. It checks the footprint has one pad per lead.

A failure stops the build. These mismatches were tried, and each was rejected:

- 2N5457 declared S-D-G on `Q_NJFET_DSG`;
- J177 on an N-channel symbol;
- InterFET's S-G-D 2N3819 on the stock `2N3819` symbol;
- 2N4416A on a 3-pin symbol with the 4-pad TO-72 footprint;
- 2N4416A on the 3-pad TO-18 footprint;
- a duplicate row.

### Pinout discrepancies

The same type number has different lead orders from different makers:

| Part | InterFET | Central | onsemi |
|---|---|---|---|
| 2N3819 | S-G-D | D-G-S | (obsolete) |
| 2N5457, 2N5460-62, J201, 2N5484-86 | S-D-G | D-S-G | (obsolete) |
| PN4391-93 (TO-92) | S-D-G | D-S-G | n/a |
| J111-J113 | S-D-G | n/a | drawn D-S-G, not numbered |
| J176 | S/D-G-S/D (interchangeable) | n/a | D-G-S |
| 2N4391-93 (TO-18) | S-D-G (gate on case) | S-D-G | n/a |
| 2N4416/A (TO-72) | S-D-G-case | S-D-G-case | n/a |

D and S are interchangeable on these symmetric-geometry parts in practice. But each
row follows its own maker's sheet, so the symbol pin numbers match the footprint pads
for the part actually ordered.

**Stock symbols:**

- `Transistor_FET:2N3819` is D-G-S. That matches Central's sheet but not InterFET's.
- `Transistor_FET:BF245A` (and `BF245B`/`BF245C`, which extend it) is G-S-D. That
  matches onsemi's BF245 style 23, so the BF245 rows use the part symbols.
- `Transistor_FET:BF244A` (and `BF244B`/`BF244C`) is D-G-S, which matches the
  Fairchild BF244A/B/C sheet it links: that sheet's TO-92 art is drawn from the
  rounded back, so its labels "S G D" read pin 3 to pin 1 (the same Fairchild art
  labels the 2N3904 "C B E"). The BF244 rows follow that sheet on the stock symbols.
  onsemi's BF245A/D (Motorola heritage) instead gives BF244A/B as case 29-11 style
  22, 1=S 2=G 3=D, so the BF244 pinout differs between makers. `Transistor_FET:2N3819`
  extends `BF244A`, which matches Central's D-G-S 2N3819.
- `Transistor_FET:2N3819` carries the `Package_TO_SOT_THT:TO-92` footprint property;
  the row's `kicad_footprint` (`TO-92_Inline`) governs.

## Data notes

- **InterFET VRGS** is one rating for both reverse gate-source and gate-drain voltage.
  It is stored as `VDG`.
- **J111-J113:** the maximum-ratings table gives VRGS 40V for the plain and `A` grades
  alike. But the plain grades guarantee only BVGSS 35V min, so the column reads
  `VDG 40V (BVGSS 35V min)`.
  - J113's VGS(off) has only a maximum (-3V).
  - The sheet gives no gfs line; the description uses the front-page "15mS typical".
- **2N4391-93:** InterFET rates Pd 1.8W at Ta = 25 C (Central's sheet gives the same
  figure). It is stored as printed, though a can of this size will reach 1.8W only
  with a heat sink. The sheet gives no gfs.
- **2N4416A:** the max-ratings table highlights the A grade's VRGS of 35V; plain
  2N4416 is 30V.
- **J176/J177:** the sheet marks leads 1 and 3 "S/D" (interchangeable). Pin 1 is taken
  as source. The description's "gfs 10mS typ" is the sheet's front-page figure. Pd is
  the TO-92 value (500mW; the SOT-23 value is 350mW).
- **J175:** no gfs on the sheet.
- **Central 2N3819:** |yfs| 2-6.5mS is printed at f = 1.0MHz. InterFET gives the same
  limits at 1kHz. The row follows Central's sheet.
- **Central 2N5460-62:** the sheet prints magnitudes (VDS=15V, ID=1.0uA); the rows
  sign them for P-channel.
- **LSK170:**
  - Ratings: VGSS 40V and VGDS 40V, stored as `VDG 40V`; Pd 400mW; Tj 135C
    (operating).
  - One VGS(off) spec (-0.2 to -2V) and one gfs spec (14mS min, 22mS typ, full
    conduction) cover all four IDSS grades.
  - The description gives the 1kHz noise figure, en 0.9 typ / 1.9 max nV/rtHz at
    ID=2mA. The 10Hz figure is 1.4 typ / 4.0 max and is not stored.
  - The sheet draws the TO-92 in top view with leads numbered 1 D, 2 G, 3 S.
- **MPF102:** onsemi rates Tj 125C. The sheet prints |yfs| as 2000-7500 "mmhos"; that
  is micromhos, so 2-7.5mS.
- **BF245A/B/C:**
  - The sheet rates ID 100mA, the only drain-current rating in the table, so
    `i_c_d_max` is filled for these rows.
  - The sheet gives no junction temperature, only a "storage channel" range of -65 to
    +150C, so the column reads `150C (channel/storage range)`.
  - VGS(off) (-0.5 to -8V) and |yfs| (3-6.5mS) are common to all grades.
- **2N3820:** Central's sheet prints magnitudes (VDS=10V, ID=10uA); the row signs them
  for P-channel. VGS(off) has only a maximum (8V).
- **RoHS:** `rohs` is NULL for BF245x and 2N3820, whose sheets don't state it, and
  `Yes` for MPF102G (the Pb-free code), the LSK170 ("All standard parts are RoHS
  compliant") and every current part.
- **Not filled:** operating temperature and the other core fields the bjt generators
  also leave empty.

## Lifecycle (2026-12-02)

27 rows are stored Active and 8 Obsolete (BF244A/B/C added 2026-12-06), from the makers' sites on 2026-12-02 and,
for the LSK170, the supplied sheet:

- **Central:** its parametric search (JFETs, all records) lists every Central part used
  as a current through-hole product, and none of the sheets carries an appended PDN.
- **InterFET:** InterFET publishes no lifecycle status. A part counts as current when
  interfet.com links its sheet and that sheet's ordering table lists the
  through-hole bulk code. The evidence is stronger for some parts than others:
  - **Seen in a product table:** 2N4391-93, 2N4416A, 2N5485, 2N5486, J111, J112 and
    J310 appear in InterFET's server-rendered application and master-table pages,
    which show only the first 25 rows of each table.
  - **Sheet only:** J113, J201, J202, 2N5484 and J175-J177. These rest on the sheet
    alone. The J176/J177 sheet was revised in November 2023.

- **Linear Systems:** LSK170A-D are stored Active. The source is the rev A22 sheet Dave
  supplied, which lists them as standard parts and doesn't mark them obsolete.
  linearsystems.com blocks scripted access, so the site was not checked.
- **Obsolete (5 rows):**
  - **MPF102G:** onsemi's MPF102 product page lists MPF102 and MPF102G as Obsolete.
  - **BF245A, BF245B:** onsemi's product pages and its JFET category list both as
    Obsolete.
  - **BF245C:** onsemi no longer lists BF245C at all (no product page). The row comes
    from the BF245A/D sheet, which covers all four BF245 grades.
  - **2N3820:** Central PDN01101 (Rev 001, 8 Jun 2021, appended to the sheet)
    classifies it as End of Life, discontinued 18 Jan 2019, with no suggested
    replacement. It is stored as Obsolete, as asked.

**A distributor check is still owed.** Digi-Key and Mouser were not tried (they refuse
scripted fetches), so nobody has checked these rows against distributor status or
recent PDNs. The InterFET sheet-only rows need it most.

## Not added

| Part | Why |
|---|---|
| 2N4416, PN4416 | the brief asked for one of the 4416 family; 2N4416A covers it (same die, BVGSS 35V vs 30V) |
| onsemi J111/J112/J113 | Active, but InterFET's sheet was preferred (see Sources) |
| Central J201 | Active, but InterFET's J201/J202 sheet covers the pair |
| onsemi J175-D26Z, J176-D74Z | Last Shipments / Active-Not-Recommended; InterFET makes both |
| onsemi Motorola-heritage codes | all Obsolete: 2N3819, 2N5457/58(G), 2N5460-62(G), 2N5486(G), J309/J310(G), J110, J111/J112 RL codes, MPF4392/4393 |

MPF102, BF245A/B/C and 2N3820 were first listed here as obsolete with no current
maker. They were then added as Obsolete rows for existing designs (see Lifecycle).
LSK170 was first left out because its sheet couldn't be fetched; it was added from the
sheet Dave supplied.

## Fetching

| Site | Result |
|---|---|
| onsemi | `product.do?id=<part>` and `/download/data-sheet/pdf/<x>.pdf` work with curl and a browser User-Agent. An unknown id returns the JFET category page, whose JSON-LD lists every JFET orderable part with its status |
| Central | `www.centralsemi.com` and `my.centralsemi.com/paraSearch/parametricSearch_v1_1.php` work. The JFET table is a form POST (`task=bldPartTable2`, `PGroup=30`, `subGroup=10`, `rcdPerPage=9999`). PDFs come from `central.aeminc.com/datasheets/<NAME>.PDF` |
| InterFET | Pages and `/wp-content/uploads/jfet-<parts>-interfet.pdf` work with curl. The sitemap (`/page-sitemap.xml`) and application pages give the sheet links, and other sheet names could be guessed from the pattern. The site is slow: one 200 kB PDF took about two minutes. The master and cross-reference tables load their rows through a server-side AJAX endpoint, which was not queried, so only their first 25 rows were seen |
| Linear Systems | Blocked: every URL, including direct PDF paths, returns a "Checking Your Request" bot challenge. The LSK170 sheet was supplied by Dave |
| Digi-Key, Mouser | Not tried (they block scripted fetches) |
| Browser automation | Not used (on hold) |

## Results

- **Rows:** 35 in the new `jfet` table: 27 Active and 8 Obsolete (BF244A/B/C added 2026-12-06).

  | Group | Rows | Parts |
  |---|---|---|
  | N-channel general purpose / amplifier | 11 | 2N3819, 2N5457-59, 2N5484-86, J201, J202, J310, 2N4416A |
  | N-channel low-noise audio | 4 | LSK170A, LSK170B, LSK170C, LSK170D |
  | N-channel switch | 6 | J111-J113, 2N4391-93 |
  | P-channel | 6 | 2N5460-62, J175-J177 |
  | Obsolete, for existing designs | 5 | MPF102, BF245A, BF245B, BF245C (N); 2N3820 (P) |

- **By maker:** InterFET 16, Central 8, Linear Systems 4, onsemi 4.
- **Checks at generation:**
  - every symbol passed the pinout and channel check;
  - every footprint resolves in the stock KiCad 10 library, with one pad per lead;
  - every data sheet path exists.
- **Build and tests:** all pass:
  - `make schema`;
  - `make jfet-generate && make jfet-build`;
  - `make && make verify`;
  - `uv run pytest -q tests/` (226 passed).
- **Spot checks against the sheets:** MPN, value, symbol, footprint and every tail
  field match for 2N5459 PBFREE, J310, 2N4392, J177 and 2N4416A, and for the
  follow-up rows LSK170B, MPF102G, BF245C and 2N3820.

## Follow-ups

- **Distributor lifecycle check** at Digi-Key/Mouser from a browser, especially the
  InterFET sheet-only rows (J113, J201, J202, 2N5484, J175-J177).
- **LSK170 lifecycle and other Linear Systems parts** (LSK189, LSJ74) once
  linearsystems.com can be reached.
- **SPICE:** InterFET publishes JFET models (`interfet.com/jfet-spice-models/`) and
  Central offers them on request. Parking them in `spice/<mfr>/` would replace the
  generic built-in model.
- **TO-92 versions of the cans:** InterFET's PN4391-93 and PN4416/A, if TO-92 switch
  or VHF parts are wanted.
