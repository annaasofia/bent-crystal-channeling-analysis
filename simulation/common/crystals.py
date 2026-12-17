"""
Crystals simulated in this folder (lengths in m, angles in rad).

    from crystals import CRYSTALS
    c = CRYSTALS["tccp"]      # c["length"], c["x"], c["y"], c["bending_angle"]

x is the bending plane (width of the crystal face), y the other transverse size.
"""
CRYSTALS = {
    # long crystal of the H8 data (CERN production, clamped holder)
    "long":  dict(length=74e-3,   x=2e-3, y=12.8e-3, bending_angle=6e-3),
    # short crystal with the dimensions of a TCCS
    "short": dict(length=4e-3,    x=2e-3, y=35e-3,   bending_angle=50e-6),
    # TWOCRYST crystals
    "tccp":  dict(length=70e-3,   x=2e-3, y=8e-3,    bending_angle=7e-3),
    "tccpa": dict(length=70.5e-3, x=2e-3, y=22.5e-3, bending_angle=13.3e-3),
}
