"""Assembly legends kept separate from copper geometry."""

import pcbnew as k


def apply(b):
    for ref, obj in b.footprints.items():
        if ref.startswith("H"):
            continue
        field = obj.Reference()
        field.SetLayer(k.F_Fab)
        field.SetPosition(obj.GetPosition())
        field.SetTextSize(k.VECTOR2I(k.FromMM(0.6), k.FromMM(0.6)))
        field.SetTextThickness(k.FromMM(0.10))
        field.SetVisible(False)
        for ix, model in enumerate(obj.Models()):
            f = model.m_Filename
            if ref in ("U2", "U3"):
                model.m_Filename = f.replace("_Mask2.46x2.31mm", "")
            if ref == "J3":
                model.m_Filename = "${KICAD9_3DMODEL_DIR}/TerminalBlock_Phoenix.3dshapes/TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal.step"
            obj.Models()[ix] = model
    m = k.FP_3DMODEL()
    m.m_Filename = "${KICAD9_3DMODEL_DIR}/Module.3dshapes/RaspberryPi_Pico_WH.step"
    m.m_Offset.x = 8.89
    m.m_Offset.y = -24.13
    m.m_Offset.z = 8.50
    b.footprints["J1"].Models().append(m)
    # Silkscreen orientation is as seen from above. Pin 1 is the angular pad.
    for i, label in enumerate(("STOCK", "EDGE L", "EDGE R", "OUT", "DROP", "PAD")):
        b.text(14.5 + 11.4 * i, 1.1, f"{16 + i} {label}", 0.84)
    b.text(44.1, 20.9, "22 REL")
    b.text(64.75, 12, "7 SEAT")
    for i in range(3):
        b.text(14.65 if i == 0 else 13.25 + 11 * i, 20.75, f"{23 + i} TX")
    for i, label in enumerate(("RELAY", "EXIT", "POCKET", "WING R", "GRIT L")):
        b.text(9.55, 14.5 + 11 * i, f"{8 + i} {label}", 0.84, 90)
    b.text(14.5, 74, "13 GRIT R")
    b.text(15.25, 60.9, "14 STOP")
    b.text(36.25, 47.1, "15 INDEX")
    b.text(38.5, 62.9, "6 ADC")
    b.text(4, 73.5, "5 I2C")
    b.text(36.25, 83.7, "4 LOGIC - +")
    b.text(103.6, 8.7, "3 ACT", 0.92)
    b.text(103.6, 10.6, "-     +", 0.95)
    b.text(104.3, 6.5, "5.1 V", 1.25)
    for i, label in enumerate(("PICK", "SEP", "RELAY", "EXIT")):
        b.text(115.3, [48.25, 37.75, 69.25, 58.75][i], f"{26 + i} {label}", 0.86, 90)
    for i, label in enumerate(("30", "31", "32", "33", "34")):
        b.text(96.8 + 3.8 * i, 22.8, label)
    b.text(104.4, 32.6, "R    E    L    R    G", 0.85)
    for y, label in zip((25, 27.54, 30.08), ("-", "+", "S"), strict=True):
        b.text(114.25, y, label, 1)
    b.text(25, 49.3, "U1   0x20", 0.91)
    b.text(86, 32, "U4")
    for k2, y in enumerate([43, 64]):
        b.text(87.3, y + 4.8, f"U{k2 + 2}   8833")
    b.text(60, 30, "ANTENNA", 1.15)
    b.text(60, 32, "KEEP CLEAR")
    b.text(60, 48, "PICO WH", 1.4)
    b.text(60, 83, "USB  v", 1.15)
    b.text(71.75, 83.4, "1")
    b.text(89, 79.5, "OPENPLOTTER", 2.1)
    b.text(89, 82.6, "TRANSPORT   /   A2", 1.2)
    b.text(25, 25, "INPUTS   /   3V3 ONLY", 1.25)
    b.text(26, 28, "GND  +  SIGNAL")
    b.text(27, 66.5, "DRY CONTACT")
    b.text(27, 68.5, "GND   UP   DOWN")
    b.text(27, 70.5, "GND   OPEN   SHUT")
    b.text(26, 74.5, "10 = FIT + CLEAR")
    b.text(25.5, 80, "STOP SENSE")
    b.text(25.5, 82, "ONLY")
    # Service information remains readable on the unpopulated back.
    for x, y, t, size in [
        (34, 24, "OPENPLOTTER    /    TRANSPORT A2", 1.45),
        (34, 27, "3V3 INPUTS   /   NO 5V SIGNALS", 1),
        (34, 30, "KEYED INPUTS   1 GND   2 3V3   3 SIGNAL", 1),
        (34, 33, "LIMITS   1 GND   2 UP   3 DOWN", 1),
        (34, 36, "J10  1 GND   2 FIT   3 CLEAR", 1),
        (34, 39, "J7  1 GND   2 3V3   3 DATA   4 CLK", 1),
        (34, 42, "UNPLUG J32 AND J33 FOR POCKET", 1),
        (88, 23, "SWITCH AND FUSE", 1.15),
        (84, 26, "5.1V ACT FEED", 1.15),
        (84, 29, "EXTERNALLY", 1),
        (88, 34, "SERVOS  30 RELAY  31 EXIT", 1),
        (88, 37, "32 LEFT  33 RIGHT  34 CAM", 1),
    ]:
        b.text(x, y, t, size, layer=k.B_SilkS)
