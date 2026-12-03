-- db/schema/types/transistors.sql
    transistor_type TEXT,     -- npn | pnp | nmos | pmos | igbt | jfet | ...
    channels INTEGER,
    v_ce_ds_max TEXT,         -- Vce (BJT) / Vds (FET)
    i_c_d_max TEXT,           -- Ic / Id
    power_dissipation TEXT,
    hfe_typ TEXT,             -- BJT gain (null for FET)
    rds_on TEXT,              -- FET on-resistance (null for BJT)
    vgs_th TEXT,              -- FET threshold (null for BJT)
    transition_freq TEXT,     -- ft
    temp_junction_max TEXT,   -- Tj max
    idss TEXT,                -- JFET IDSS range with condition, e.g. 2-20mA @ VDS=15V (null for BJT/MOSFET)
    vgs_off TEXT              -- JFET VGS(off) range with condition, e.g. -0.5 to -6V @ VDS=15V, ID=10nA (null for BJT/MOSFET)
