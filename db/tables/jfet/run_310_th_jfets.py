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
    # TO-72 can with a separate case (shield) lead: pin 4 needs the custom symbol.
    ifet("2N4416A", "2N4416A", "njfet", "TO-72", "SDGC",
         "terra_symbols_jfet:Q_NJFET_SDG_Case", "VDG 35V", "300mW (Ta=25C)", "125C",
         "5-15mA @ VDS=15V", "-2.5 to -6V @ VDS=15V, ID=1nA",
         "4.5-7.5mS @ VDS=15V, f=1kHz; 4mS min @ f=400MHz",
         "interfet/2n4416-2n4416a.pdf",
         keywords="rf,vhf,mixer,2N4416", note="VHF amplifier and mixer; pin 4 is the case"),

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
