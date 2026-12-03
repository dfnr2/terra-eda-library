"""Shared row builder and writer for the through-hole JFET generators (run_31x).

Each generator lists its parts as `Part` records transcribed from the maker's data
sheet; `rows()` turns them into jfet rows and `write()` emits the SQL.

Pinout is the trap with leaded JFETs: the same type number has different lead orders
from different makers (Central's 2N5457 is D-S-G, InterFET's is S-D-G; Central's
2N3819 is D-G-S, InterFET's S-G-D). Every Part states the lead order its own data
sheet gives (`pinout`, pin 1 first; "C" is a separate case lead), and `rows()` checks
it, pin by pin, against the pin names of the symbol it names, parsed from the stock
KiCad library (or terra_symbols_jfet for the metal-can case-lead symbol). It also
checks the symbol draws the right channel and that the footprint has one pad per
symbol pin. Any mismatch stops the build.
"""
import re
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
KICAD_SYMBOLS = Path("/usr/share/kicad/symbols")
KICAD_FOOTPRINTS = Path("/usr/share/kicad/footprints")
TERRA_SYMBOLS = REPO / "kicad_symbols"

COLS = [
    "unique_id", "part_locator", "mpn", "manufacturer", "package", "value",
    "description", "datasheet", "manufacturer_link", "kicad_symbol",
    "kicad_footprint", "lifecycle_status", "rohs", "allow_substitution", "tracking",
    "created_by", "source", "dump_priority", "tier", "keywords", "pin_count",
    "sim_device", "sim_pins", "transistor_type", "channels", "v_ce_ds_max",
    "i_c_d_max", "power_dissipation", "hfe_typ", "rds_on", "vgs_th",
    "transition_freq", "temp_junction_max", "idss", "vgs_off",
]

MANUFACTURERS = {  # short (unique_id prefix) -> manufacturer name
    "InterFET": "InterFET",
    "Central": "Central Semiconductor",
    "onsemi": "onsemi",
    "LinearSystems": "Linear Systems",
}

# Package -> stock footprint. Bulk TO-92 from both makers has straight leads on the
# 1.27 mm JEDEC pitch. TO-18 here is the 3-lead can with the gate on the case; TO-72
# has a fourth, separate case lead.
FOOTPRINTS = {
    "TO-92": "Package_TO_SOT_THT:TO-92_Inline",
    "TO-18": "Package_TO_SOT_THT:TO-18-3",
    "TO-72": "Package_TO_SOT_THT:TO-72-4",
}

# Libraries whose symbols a row may name, and where each lives.
SYMBOL_LIBS = {
    "Device": KICAD_SYMBOLS / "Device.kicad_sym",
    "Transistor_FET": KICAD_SYMBOLS / "Transistor_FET.kicad_sym",
    "terra_symbols_jfet": TERRA_SYMBOLS / "terra_symbols_jfet.kicad_sym",
}

PIN_LETTER = {"D": "D", "G": "G", "S": "S", "Case": "C"}


@dataclass
class Part:
    short: str          # MANUFACTURERS key
    mpn: str            # orderable code
    value: str          # schematic label (the type number)
    polarity: str       # "njfet" | "pjfet"
    package: str        # FOOTPRINTS key
    pinout: str         # lead order from the data sheet, pin 1 first ("SDG", "SDGC")
    symbol: str         # "<lib>:<name>"
    vmax: str           # "VDS 25V" / "VDG 40V": the drain voltage rating, labelled
    pd: str             # "310mW (Ta=25C)"
    tj: str             # "150C"
    idss: str           # "1-5mA @ VDS=15V"
    vgs_off: str        # "-0.5 to -6V @ VDS=15V, ID=10nA"
    gfs: str | None     # forward transconductance for the description, or None
    datasheet: str      # path under datasheets/
    packing: str        # "bulk" ...
    rds_on: str | None = None   # switch types only
    id_max: str | None = None   # only if the sheet rates a drain current
    lifecycle: str = "Active"
    rohs: str | None = "Yes"   # None where an obsolete part's sheet says nothing
    link: str | None = None
    note: str = ""      # extra description text
    keywords: str = ""  # extra comma-separated keywords


def _parse_lib(path):
    """Map symbol name -> (pin-letter string in pin-number order, polarity text),
    with `extends` resolved."""
    text = path.read_text()
    syms = {}
    for block in re.split(r'\n\t\(symbol "', text)[1:]:
        name = block.split('"', 1)[0]
        ext = re.search(r'\(extends "([^"]+)"\)', block)
        pins = re.findall(r'\(pin \w+ \w+.*?\(name "([^"]*)".*?\(number "([^"]*)"',
                          block, re.S)
        desc = " ".join(re.findall(
            r'\(property "(?:Description|ki_keywords)" "([^"]*)"', block))
        syms[name] = (ext.group(1) if ext else None, pins, desc)
    out = {}
    for name in syms:
        ext, pins, desc = syms[name]
        while not pins and ext:
            ext, pins, _ = syms[ext]
        by_num = {num: nm for nm, num in pins}
        if not all(n.isdigit() for n in by_num):
            continue  # not a discrete-transistor symbol
        letters = "".join(PIN_LETTER.get(by_num[n], "?")
                          for n in sorted(by_num, key=int))
        out[name] = (letters, f"{name} {desc}")
    return out


def _symbol_polarity(name, text):
    """'njfet' / 'pjfet' as the symbol draws it, from its name or description."""
    if "NJFET" in name or re.search(r"N-Channel|N-JFET", text):
        return "njfet"
    if "PJFET" in name or re.search(r"P-Channel|P-JFET", text):
        return "pjfet"
    return None


def _pad_count(footprint):
    lib, fp = footprint.split(":")
    path = KICAD_FOOTPRINTS / f"{lib}.pretty" / f"{fp}.kicad_mod"
    if not path.is_file():
        return None
    return len(set(re.findall(r'\(pad "([^"]+)"', path.read_text())))


def _token(v):
    return v.split()[-1].lower()


def rows(parts, created_by):
    libs = {}
    for lib, path in SYMBOL_LIBS.items():
        if path.is_file():
            libs[lib] = _parse_lib(path)
        elif lib == "terra_symbols_jfet":
            raise SystemExit(f"missing {path}")
        else:
            print(f"  warning: stock {lib} library not found; pinout check skipped")
    for p in parts:
        if p.short not in MANUFACTURERS:
            raise SystemExit(f"{p.mpn}: unknown manufacturer {p.short}")
        if p.polarity not in ("njfet", "pjfet"):
            raise SystemExit(f"{p.mpn}: bad polarity {p.polarity}")
        if sorted(p.pinout.replace("C", "")) != ["D", "G", "S"]:
            raise SystemExit(f"{p.mpn}: bad pinout {p.pinout}")
        lib, name = p.symbol.split(":")
        if lib in libs:
            if name not in libs[lib]:
                raise SystemExit(f"{p.mpn}: no symbol {p.symbol}")
            letters, text = libs[lib][name]
            if letters != p.pinout:
                raise SystemExit(f"{p.mpn}: data sheet pinout {p.pinout} but "
                                 f"{p.symbol} pins are {letters}")
            if _symbol_polarity(name, text) != p.polarity:
                raise SystemExit(f"{p.mpn}: {p.polarity} part on {p.symbol}")
        elif lib not in SYMBOL_LIBS:
            raise SystemExit(f"{p.mpn}: symbol library {lib} not allowed")
        footprint = FOOTPRINTS[p.package]
        pads = _pad_count(footprint)
        if KICAD_FOOTPRINTS.is_dir() and pads is None:
            raise SystemExit(f"{p.mpn}: missing footprint {footprint}")
        if pads is not None and pads != len(p.pinout):
            raise SystemExit(f"{p.mpn}: {footprint} has {pads} pads for "
                             f"{len(p.pinout)} leads")
        datasheet = REPO / "datasheets" / p.datasheet
        if not datasheet.is_file():
            raise SystemExit(f"{p.mpn}: missing datasheet {datasheet}")

        ch = "N" if p.polarity == "njfet" else "P"
        leads = "-".join("case" if c == "C" else c for c in p.pinout)
        desc = (f"{MANUFACTURERS[p.short]} {p.value} {ch}-channel JFET, {p.vmax}, "
                f"IDSS {p.idss}, VGS(off) {p.vgs_off}")
        if p.gfs:
            desc += f", gfs {p.gfs}"
        if p.rds_on:
            desc += f", rDS(on) {p.rds_on}"
        desc += f", Pd {p.pd}, {p.package} {leads}, {p.packing}"
        if p.note:
            desc += f"; {p.note}"
        kw = ["jfet", p.polarity, f"{ch.lower()}-channel", "transistor",
              "through-hole", p.package]
        if p.package != "TO-92":
            kw.append("metal-can")
        kw += [k for k in p.keywords.split(",") if k]
        kw.append(p.value)
        # ngspice's built-in JFET model takes D, G, S; map the leads in data sheet
        # order. The TO-72 case lead has no model terminal, so that part gets none.
        sim = "C" not in p.pinout
        yield {
            "unique_id": f"{p.short}-{p.mpn.replace(' ', '-')}",
            "part_locator": (f"jfet-{ch.lower()}-{_token(p.vmax)}-"
                             f"idss{p.idss.split()[0].lower()}-"
                             f"{p.package.lower().replace('-', '')}"),
            "mpn": p.mpn, "manufacturer": MANUFACTURERS[p.short],
            "package": p.package, "value": p.value, "description": desc,
            "datasheet": "${TERRA_EDA_LIB}/datasheets/" + p.datasheet,
            "manufacturer_link": p.link, "kicad_symbol": p.symbol,
            "kicad_footprint": footprint, "lifecycle_status": p.lifecycle,
            "rohs": p.rohs, "allow_substitution": "No", "tracking": "No",
            "created_by": created_by, "source": None, "dump_priority": 0, "tier": 2,
            "keywords": ",".join(kw), "pin_count": str(len(p.pinout)),
            "sim_device": p.polarity.upper() if sim else None,
            "sim_pins": " ".join(f"{i + 1}={c}" for i, c in enumerate(p.pinout))
            if sim else None,
            "transistor_type": p.polarity, "channels": 1,
            "v_ce_ds_max": p.vmax, "i_c_d_max": p.id_max, "power_dissipation": p.pd,
            "hfe_typ": None, "rds_on": p.rds_on, "vgs_th": None,
            "transition_freq": None, "temp_junction_max": p.tj,
            "idss": p.idss, "vgs_off": p.vgs_off,
        }


def _sql(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def write(output_file, title, created_by, parts):
    recs = list(rows(parts, created_by))
    ids = [r["unique_id"] for r in recs]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit(f"duplicate unique_id: {dupes}")
    lines = [
        f"-- Terra EDA Library - {title}",
        f"-- Generated by {created_by}. dump_priority=0, source=NULL: not dumped to static SQL.",
        "",
        "BEGIN TRANSACTION;",
        "",
    ]
    for r in recs:
        vals = ", ".join(_sql(r[c]) for c in COLS)
        lines.append(f"INSERT INTO jfet ({', '.join(COLS)}) VALUES ({vals});")
    lines += ["", "COMMIT;", ""]
    output_file.write_text("\n".join(lines))
    print(f"Generated {output_file.name}: {len(recs)} parts")
    for r in recs:
        if r["lifecycle_status"] != "Active":
            print(f"  {r['lifecycle_status']}: {r['mpn']}")
