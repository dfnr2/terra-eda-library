#!/usr/bin/env python3
"""Classic through-hole JFETs: TO-92, plus TO-18/TO-72 metal cans for parts that
only come that way.

Sources (plans/jfet-through-hole-classics.md has the detail):

  - InterFET, the main current maker of the classic JFET types. Plain type number =
    bulk, straight leads (1.27 mm, TO-92_Inline). InterFET publishes no lifecycle
    status; a part counts as current when interfet.com links its sheet and the sheet's
    ordering table lists the through-hole code.
  - Central Semiconductor where its parametric search lists the part and InterFET
    doesn't make the whole family (2N5457-59, 2N5460-62), or where its pinout matches
    a stock part symbol (2N3819). Ordering code "<type> PBFREE" (bulk, straight leads).
  - Linear Systems LSK170A-D (the 2SK170 replacement), from the rev A22 sheet Dave
    supplied: linearsystems.com blocks scripted access. The sheet's standard part
    call-out "LSK170x TO-92 3L RoHS" is the MPN.
  - Obsolete parts kept because existing designs use them, each from its last
    maker's sheet and stored lifecycle_status 'Obsolete': onsemi MPF102G and
    BF245A/B/C (onsemi product pages: Obsolete; BF245C no longer listed), Central
    2N3820 (end of life under Central PDN01101, discontinued 2019-01-18).

Lead order is from each maker's own sheet; _jfet.rows() checks it against the named
symbol. The makers disagree on several types (both pinouts are in the plan):
InterFET draws its TO-92 parts S-D-G (2N5484-86, J111-13, J201/J202, J310) or S-G-D
(J174-77, 2N3819); Central draws 2N5457-62, J201 and 2N5484-86 D-S-G and 2N3819 D-G-S.

Ratings: InterFET gives one reverse gate-source / gate-drain rating (VRGS), stored as
"VDG"; Central rates VDS where it gives one, else VDG. Neither maker rates a drain
current for these parts, so i_c_d_max is NULL. Pd is at Ta = 25 C.

Signs: VGS(off) carries the channel's sign (negative for N, positive for P). IDSS is
a magnitude. Test conditions carry the channel's sign too, so P-channel conditions
read VDS=-15V even where Central prints magnitudes.

Generated output (dump_priority=0, source=NULL) is not dumped to static SQL.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _jfet import Part, write  # noqa: E402

OUTPUT_FILE = HERE / "jfet_generated_310_th_jfets.sql"
CREATED_BY = Path(__file__).name

IF_LINK = "https://interfet.com/jfet-master-table/"


def ifet(*args, **kw):
    return Part("InterFET", *args, link=IF_LINK, packing="bulk", **kw)


def central(*args, **kw):
    return Part("Central", *args, packing="bulk", **kw)


def onsemi(*args, **kw):
    return Part("onsemi", *args, packing="bulk", **kw)


def lsk170(grade, idss):
    # TO-92 top view: 1 drain, 2 gate, 3 source. One VGS(off), gfs and noise spec
    # covers every IDSS grade.
    return Part("LinearSystems", f"LSK170{grade} TO-92 3L RoHS", f"LSK170{grade}",
                "njfet", "TO-92", "DGS", "Device:Q_NJFET_DGS", "VDG 40V",
                "400mW (Ta=25C)", "135C", f"{idss} @ VDS=10V",
                "-0.2 to -2V @ VDS=10V, ID=1nA",
                "14mS min, 22mS typ @ VDS=10V, VGS=0V, f=1kHz",
                "linear-systems/lsk170.pdf", "bulk",
                keywords="audio,low-noise,2SK170,LSK170",
                note=(f"IDSS grade {grade}; ultra-low noise en 0.9nV/rtHz typ, "
                      "1.9nV/rtHz max @ VDS=10V, ID=2mA, f=1kHz; 2SK170 replacement"))


def on_link(mpn):
    return f"https://www.onsemi.com/PowerSolutions/product.do?id={mpn}"


PARTS = [
    # --- N-channel general purpose / amplifier -----------------------------------
    # Central 2N3819 is D-G-S, which matches the stock Transistor_FET:2N3819 symbol
    # (InterFET's 2N3819 is S-G-D and would need the generic symbol).
    central("2N3819 PBFREE", "2N3819", "njfet", "TO-92", "DGS",
            "Transistor_FET:2N3819", "VDS 25V", "360mW (Ta=25C)", "150C",
            "2-20mA @ VDS=15V", "-8V max @ VDS=15V, ID=2nA",
            "2-6.5mS (|yfs| @ VDS=15V, f=1MHz)", "central/2n3819.pdf",
            keywords="general-purpose,rf,mixer", note="RF amplifier and mixer"),
    central("2N5457 PBFREE", "2N5457", "njfet", "TO-92", "DSG",
            "Device:Q_NJFET_DSG", "VDS 25V", "310mW (Ta=25C)", "150C",
            "1-5mA @ VDS=15V", "-0.5 to -6V @ VDS=15V, ID=10nA",
            "1-5mS @ VDS=15V, f=1kHz", "central/2n5457-2n5459.pdf",
            keywords="general-purpose,audio"),
    central("2N5458 PBFREE", "2N5458", "njfet", "TO-92", "DSG",
            "Device:Q_NJFET_DSG", "VDS 25V", "310mW (Ta=25C)", "150C",
            "2-9mA @ VDS=15V", "-1 to -7V @ VDS=15V, ID=10nA",
            "1.5-5.5mS @ VDS=15V, f=1kHz", "central/2n5457-2n5459.pdf",
            keywords="general-purpose,audio"),
    central("2N5459 PBFREE", "2N5459", "njfet", "TO-92", "DSG",
            "Device:Q_NJFET_DSG", "VDS 25V", "310mW (Ta=25C)", "150C",
            "4-16mA @ VDS=15V", "-2 to -8V @ VDS=15V, ID=10nA",
            "2-6mS @ VDS=15V, f=1kHz", "central/2n5457-2n5459.pdf",
            keywords="general-purpose,audio"),
    ifet("2N5484", "2N5484", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 25V", "360mW (Ta=25C)", "125C",
         "1-5mA @ VDS=15V", "-0.3 to -3V @ VDS=15V, ID=10nA",
         "2.5mS min @ VDS=15V, f=100MHz", "interfet/2n5484-2n5485-2n5486.pdf",
         keywords="rf,vhf,uhf", note="VHF/UHF amplifier"),
    ifet("2N5485", "2N5485", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 25V", "360mW (Ta=25C)", "125C",
         "4-10mA @ VDS=15V", "-0.5 to -4V @ VDS=15V, ID=10nA",
         "3mS min @ VDS=15V, f=400MHz", "interfet/2n5484-2n5485-2n5486.pdf",
         keywords="rf,vhf,uhf", note="VHF/UHF amplifier"),
    ifet("2N5486", "2N5486", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 25V", "360mW (Ta=25C)", "125C",
         "8-20mA @ VDS=15V", "-2 to -6V @ VDS=15V, ID=10nA",
         "3.5mS min @ VDS=15V, f=400MHz", "interfet/2n5484-2n5485-2n5486.pdf",
         keywords="rf,vhf,uhf", note="VHF/UHF amplifier"),
    ifet("J201", "J201", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V", "360mW (Ta=25C)", "125C",
         "0.2-1mA @ VDS=20V", "-0.3 to -1.5V @ VDS=20V, ID=10nA",
         "0.5mS min @ VDS=20V, f=1kHz", "interfet/j201-j202.pdf",
         keywords="audio,low-noise,low-cutoff", note="low-level audio amplifier"),
    ifet("J202", "J202", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V", "360mW (Ta=25C)", "125C",
         "0.9-4.5mA @ VDS=20V", "-0.8 to -4V @ VDS=20V, ID=10nA",
         "1mS min @ VDS=20V, f=1kHz", "interfet/j201-j202.pdf",
         keywords="audio,low-noise", note="low-level audio amplifier"),
    ifet("J310", "J310", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 25V", "360mW (Ta=25C)", "125C",
         "24-60mA @ VDS=10V", "-2 to -6.5V @ VDS=10V, ID=1nA",
         "8mS min @ VDS=10V, ID=10mA, f=1kHz", "interfet/j308-j309-j310.pdf",
         keywords="rf,vhf,uhf,oscillator,mixer", note="VHF/UHF amplifier, mixer, oscillator"),
    # --- N-channel low-noise audio ---------------------------------------------
    lsk170("A", "2.6-6.5mA"),
    lsk170("B", "6-12mA"),
    lsk170("C", "10-20mA"),
    lsk170("D", "18-30mA"),
    # TO-72 can with a separate case (shield) lead: pin 4 needs the custom symbol.
    ifet("2N4416A", "2N4416A", "njfet", "TO-72", "SDGC",
         "terra_symbols_jfet:Q_NJFET_SDG_Case", "VDG 35V", "300mW (Ta=25C)", "125C",
         "5-15mA @ VDS=15V", "-2.5 to -6V @ VDS=15V, ID=1nA",
         "4.5-7.5mS @ VDS=15V, f=1kHz; 4mS min @ f=400MHz",
         "interfet/2n4416-2n4416a.pdf",
         keywords="rf,vhf,mixer,2N4416", note="VHF amplifier and mixer; pin 4 is the case"),

    # --- Obsolete N-channel amplifiers, kept for existing designs ---------------
    # MPF102: onsemi case 29-11 style 5 (1 drain, 2 source, 3 gate). MPF102G is the
    # Pb-free code that replaced plain MPF102; both are Obsolete.
    onsemi("MPF102G", "MPF102", "njfet", "TO-92", "DSG", "Device:Q_NJFET_DSG",
           "VDS 25V", "350mW (Ta=25C)", "125C",
           "2-20mA @ VDS=15V", "-8V max @ VDS=15V, ID=2nA",
           "2-7.5mS (|yfs| @ VDS=15V, f=1kHz)", "onsemi/mpf102-d.pdf",
           lifecycle="Obsolete", link=on_link("MPF102G"),
           keywords="general-purpose,rf,vhf", note="VHF amplifier; obsolete"),
    # BF245A/B/C: onsemi case 29-11 style 23 (1 gate, 2 source, 3 drain), which is
    # the stock Transistor_FET:BF245A pin order. The sheet rates ID 100mA and gives
    # only a -65 to +150C storage/channel range, no separate Tj.
    onsemi("BF245A", "BF245A", "njfet", "TO-92", "GSD", "Transistor_FET:BF245A",
           "VDS 30V", "350mW (Ta=25C)", "150C (channel/storage range)",
           "2-6.5mA @ VDS=15V", "-0.5 to -8V @ VDS=15V, ID=10nA",
           "3-6.5mS (|yfs| @ VDS=15V, f=1kHz)", "onsemi/bf245a-d.pdf",
           id_max="100mA", lifecycle="Obsolete", rohs=None, link=on_link("BF245A"),
           keywords="rf,vhf,uhf", note="VHF/UHF amplifier; IDSS group A; obsolete"),
    onsemi("BF245B", "BF245B", "njfet", "TO-92", "GSD", "Transistor_FET:BF245B",
           "VDS 30V", "350mW (Ta=25C)", "150C (channel/storage range)",
           "6-15mA @ VDS=15V", "-0.5 to -8V @ VDS=15V, ID=10nA",
           "3-6.5mS (|yfs| @ VDS=15V, f=1kHz)", "onsemi/bf245a-d.pdf",
           id_max="100mA", lifecycle="Obsolete", rohs=None, link=on_link("BF245B"),
           keywords="rf,vhf,uhf", note="VHF/UHF amplifier; IDSS group B; obsolete"),
    onsemi("BF245C", "BF245C", "njfet", "TO-92", "GSD", "Transistor_FET:BF245C",
           "VDS 30V", "350mW (Ta=25C)", "150C (channel/storage range)",
           "12-25mA @ VDS=15V", "-0.5 to -8V @ VDS=15V, ID=10nA",
           "3-6.5mS (|yfs| @ VDS=15V, f=1kHz)", "onsemi/bf245a-d.pdf",
           id_max="100mA", lifecycle="Obsolete", rohs=None,
           keywords="rf,vhf,uhf", note="VHF/UHF amplifier; IDSS group C; obsolete"),
    # BF244A/B/C: Fairchild sheet (1997; Fairchild is now onsemi, whose site lists
    # BF244A and BF244C as obsolete parts and no longer lists BF244B). The sheet's
    # TO-92 art is drawn from the rounded back, so its lead labels "S G D" read
    # pin 3..1: pin 1 = D, 2 = G, 3 = S (the same art labels the 2N3904 "C B E").
    # That is the stock Transistor_FET:BF244A pin order. Note onsemi's own BF245A/D
    # sheet (Motorola heritage) gives BF244A/B as case 29-11 style 22, 1=S 2=G 3=D:
    # the BF244 pinout differs between makers.
    onsemi("BF244A", "BF244A", "njfet", "TO-92", "DGS", "Transistor_FET:BF244A",
           "VDG 30V", "350mW (Ta=25C)", "150C",
           "2-6.5mA @ VDS=15V", "-0.5 to -8V @ VDS=15V, ID=10nA",
           "3-6.5mS (|yfs| @ VDS=15V, f=1kHz)", "fairchild/bf244a-bf244b-bf244c.pdf",
           id_max="50mA", lifecycle="Obsolete", rohs=None, link=on_link("BF244A"),
           keywords="rf,vhf,uhf,mixer",
           note="RF amplifier and mixer to 450MHz; IDSS group A; Fairchild sheet; obsolete"),
    onsemi("BF244B", "BF244B", "njfet", "TO-92", "DGS", "Transistor_FET:BF244B",
           "VDG 30V", "350mW (Ta=25C)", "150C",
           "6-15mA @ VDS=15V", "-0.5 to -8V @ VDS=15V, ID=10nA",
           "3-6.5mS (|yfs| @ VDS=15V, f=1kHz)", "fairchild/bf244a-bf244b-bf244c.pdf",
           id_max="50mA", lifecycle="Obsolete", rohs=None,
           keywords="rf,vhf,uhf,mixer",
           note="RF amplifier and mixer to 450MHz; IDSS group B; Fairchild sheet; obsolete"),
    onsemi("BF244C", "BF244C", "njfet", "TO-92", "DGS", "Transistor_FET:BF244C",
           "VDG 30V", "350mW (Ta=25C)", "150C",
           "12-25mA @ VDS=15V", "-0.5 to -8V @ VDS=15V, ID=10nA",
           "3-6.5mS (|yfs| @ VDS=15V, f=1kHz)", "fairchild/bf244a-bf244b-bf244c.pdf",
           id_max="50mA", lifecycle="Obsolete", rohs=None, link=on_link("BF244C"),
           keywords="rf,vhf,uhf,mixer",
           note="RF amplifier and mixer to 450MHz; IDSS group C; Fairchild sheet; obsolete"),

    # --- N-channel switch --------------------------------------------------------
    # The sheet's maximum-ratings table gives VRGS 40V for J111-J113 and their A
    # grades alike, but guarantees only BVGSS 35V min for the plain grades.
    ifet("J111", "J111", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V (BVGSS 35V min)", "360mW (Ta=25C)", "125C",
         "20mA min @ VDS=15V", "-3 to -10V @ VDS=5V, ID=1uA",
         "15mS typ", "interfet/j111-j112-j113a.pdf",
         rds_on="30ohm max @ VDS=0.1V, VGS=0V",
         keywords="switch,analog-switch,chopper", note="analog switch"),
    ifet("J112", "J112", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V (BVGSS 35V min)", "360mW (Ta=25C)", "125C",
         "5mA min @ VDS=15V", "-1 to -5V @ VDS=5V, ID=1uA",
         "15mS typ", "interfet/j111-j112-j113a.pdf",
         rds_on="50ohm max @ VDS=0.1V, VGS=0V",
         keywords="switch,analog-switch,chopper", note="analog switch"),
    ifet("J113", "J113", "njfet", "TO-92", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V (BVGSS 35V min)", "360mW (Ta=25C)", "125C",
         "2mA min @ VDS=15V", "-3V max @ VDS=5V, ID=1uA",
         "15mS typ", "interfet/j111-j112-j113a.pdf",
         rds_on="100ohm max @ VDS=0.1V, VGS=0V",
         keywords="switch,analog-switch,chopper", note="analog switch"),
    # TO-18, gate on the case (lead 3 "Gate/Case"); InterFET rates Pd 1.8W at Ta=25C.
    ifet("2N4391", "2N4391", "njfet", "TO-18", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V", "1.8W (Ta=25C)", "125C",
         "50-150mA @ VDS=20V", "-4 to -10V @ VDS=20V, ID=1nA", None,
         "interfet/2n4391-2n4392-2n4393.pdf",
         rds_on="30ohm max @ VGS=0V, ID=1mA",
         keywords="switch,analog-switch,chopper", note="analog switch; gate on case"),
    ifet("2N4392", "2N4392", "njfet", "TO-18", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V", "1.8W (Ta=25C)", "125C",
         "25-75mA @ VDS=20V", "-2 to -5V @ VDS=20V, ID=1nA", None,
         "interfet/2n4391-2n4392-2n4393.pdf",
         rds_on="60ohm max @ VGS=0V, ID=1mA",
         keywords="switch,analog-switch,chopper", note="analog switch; gate on case"),
    ifet("2N4393", "2N4393", "njfet", "TO-18", "SDG", "Device:Q_NJFET_SDG",
         "VDG 40V", "1.8W (Ta=25C)", "125C",
         "5-30mA @ VDS=20V", "-0.5 to -3V @ VDS=20V, ID=1nA", None,
         "interfet/2n4391-2n4392-2n4393.pdf",
         rds_on="100ohm max @ VGS=0V, ID=1mA",
         keywords="switch,analog-switch,chopper", note="analog switch; gate on case"),

    # --- P-channel ---------------------------------------------------------------
    central("2N5460 PBFREE", "2N5460", "pjfet", "TO-92", "DSG",
            "Device:Q_PJFET_DSG", "VDG 40V", "310mW (Ta=25C)", "150C",
            "1-5mA @ VDS=-15V", "0.75 to 6V @ VDS=-15V, ID=-1uA",
            "1-4mS (|yfs| @ VDS=-15V, f=1kHz)", "central/2n5460-2n5462.pdf",
            keywords="general-purpose,audio"),
    central("2N5461 PBFREE", "2N5461", "pjfet", "TO-92", "DSG",
            "Device:Q_PJFET_DSG", "VDG 40V", "310mW (Ta=25C)", "150C",
            "2-9mA @ VDS=-15V", "1 to 7.5V @ VDS=-15V, ID=-1uA",
            "1.5-5mS (|yfs| @ VDS=-15V, f=1kHz)", "central/2n5460-2n5462.pdf",
            keywords="general-purpose,audio"),
    central("2N5462 PBFREE", "2N5462", "pjfet", "TO-92", "DSG",
            "Device:Q_PJFET_DSG", "VDG 40V", "310mW (Ta=25C)", "150C",
            "4-16mA @ VDS=-15V", "1.8 to 9V @ VDS=-15V, ID=-1uA",
            "2-6mS (|yfs| @ VDS=-15V, f=1kHz)", "central/2n5460-2n5462.pdf",
            keywords="general-purpose,audio"),
    # 2N3820: Central's sheet (lead code 1 drain, 2 gate, 3 source) with PDN01101
    # appended. The sheet prints magnitudes; signed here for P-channel.
    central("2N3820", "2N3820", "pjfet", "TO-92", "DGS", "Device:Q_PJFET_DGS",
            "VDS 20V", "360mW (Ta=25C)", "150C",
            "0.3-15mA @ VDS=-10V", "8V max @ VDS=-10V, ID=-10uA",
            "0.8-5mS (|yfs| @ VDS=-10V, f=1kHz)", "central/2n3820.pdf",
            lifecycle="Obsolete", rohs=None,
            keywords="general-purpose,audio", note="low-level amplifier; obsolete"),
    ifet("J175", "J175", "pjfet", "TO-92", "SGD", "Device:Q_PJFET_SGD",
         "VDG 30V", "360mW (Ta=25C)", "125C",
         "7-70mA @ VDS=-15V", "3 to 6V @ VDS=-15V, ID=-10nA", None,
         "interfet/j174-j175.pdf",
         rds_on="85ohm max @ VDS<=0.1V, VGS=0V",
         keywords="switch,analog-switch,chopper", note="analog switch"),
    # J176/J177: the sheet marks leads 1 and 3 "S/D" (interchangeable); pin 1 is
    # taken as source.
    ifet("J176", "J176", "pjfet", "TO-92", "SGD", "Device:Q_PJFET_SGD",
         "VDG 30V", "500mW (Ta=25C)", "150C",
         "2-35mA @ VDS=-15V", "1 to 4V @ VDS=-15V, ID=-10nA", "10mS typ",
         "interfet/j176-j177.pdf",
         rds_on="250ohm max @ VDS<=0.1V, VGS=0V",
         keywords="switch,analog-switch,chopper",
         note="analog switch; source and drain interchangeable"),
    ifet("J177", "J177", "pjfet", "TO-92", "SGD", "Device:Q_PJFET_SGD",
         "VDG 30V", "500mW (Ta=25C)", "150C",
         "1.5-20mA @ VDS=-15V", "0.8 to 2.25V @ VDS=-15V, ID=-10nA", "10mS typ",
         "interfet/j176-j177.pdf",
         rds_on="300ohm max @ VDS<=0.1V, VGS=0V",
         keywords="switch,analog-switch,chopper",
         note="analog switch; source and drain interchangeable"),
]


if __name__ == "__main__":
    write(OUTPUT_FILE, "through-hole JFETs (TO-92, TO-18, TO-72)", CREATED_BY, PARTS)
