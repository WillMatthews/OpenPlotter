"""Shared devices and exact order codes for the motion PCB."""

from board import Part

S = "Package_SO:"
R = "Resistor_SMD:R_"
C = "Capacitor_SMD:C_"
T = "Package_TO_SOT_SMD:"
XS = "Connector_JST:JST_XH_B{0}B-XH-A_1x0{0}_P2.50mm_Vertical"
ESP = Part(
    "ESP32-WROOM-32E",
    "Motion:ESP32-WROOM-32E",
    "C701341",
    "ESP32-WROOM-32E-N4",
    "https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf",
)
DRIVER = Part(
    "TMC2209-LA-T",
    "Package_DFN_QFN:VQFN-28-1EP_5x5mm_P0.5mm_EP3.7x3.7mm",
    "C2150710",
    "TMC2209-LA-T",
    "https://www.analog.com/media/en/technical-documentation/data-sheets/tmc2209_datasheet_rev1.09.pdf",
)
LDO = Part(
    "AP7361C-33E-13",
    T + "SOT-223-3_TabPin2",
    "C500795",
    "AP7361C-33E-13",
    "https://www.diodes.com/assets/Datasheets/AP7361C.pdf",
)
BUFFER = Part(
    "SN74AHCT1G125",
    T + "SOT-23-5",
    "C7484",
    "SN74AHCT1G125DBVR",
    "https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf",
)
MOS = Part("AO4407A", S + "SOIC-8_3.9x4.9mm_P1.27mm", "C16072", "AO4407A")
TVS = Part("SMBJ13A", "Diode_SMD:D_SMB", "C353394", "SMBJ13A")
XH = {
    i: Part(f"XH{i}", XS.format(i), code, f"B{i}B-XH-A(LF)(SN)")
    for i, code in [(2, "C158012"), (3, "C144394"), (4, "C144395")]
}
TERM = Part("5mm", "Motion:KF301-5.0-2P", "C474881", "KF301-5.0-2P")
PANEL = Part(
    "PANEL",
    "Connector_JST:JST_SH_SM06B-SRSS-TB_1x06-1MP_P1.00mm_Horizontal",
    "C160405",
    "SM06B-SRSS-TB(LF)(SN)",
)
SERVO = Part("SERVO", "Motion:HCTL_PZ254-1-03-Z-8.5", "C2894926", "PZ254-1-03-Z-8.5")
KEY = Part("B3U-1000P", "Button_Switch_SMD:SW_SPST_B3U-1000P", "C231329", "B3U-1000P")
SHUNT = Part("300m 0.5W", R + "1206_3216Metric", "C723651", "RL1206FR-7W0R3L")
R10 = Part("10k", R + "0603_1608Metric", "C25804", "0603WAF1002T5E")
R8 = Part("5k6", R + "0603_1608Metric", "C23189", "0603WAF5601T5E")
R1 = Part("1k", R + "0603_1608Metric", "C21190", "0603WAF1001T5E")
C22 = Part("22n 50V", C + "0603_1608Metric", "C21122", "CL10B223KB8NNNC")
C100 = Part("100n 50V", C + "0603_1608Metric", "C14663", "CC0603KRX7R9BB104")
C1U = Part("1u 50V", C + "0603_1608Metric", "C15849", "CL10A105KB8NNNC")
C2U = Part("2u2 16V", C + "0805_2012Metric", "C28234", "CL21B225KOFNNNE")
C10U = Part("10u 25V", C + "1206_3216Metric", "C14860", "CL31B106KAHNNNE")
BULK = Part("100u 35V", "Capacitor_SMD:CP_Elec_8x10.5", "C454289", "EEHZA1V101P")
RESERVOIR = Part(
    "470u 16V", "Capacitor_SMD:CP_Elec_8x10.5", "C108859", "16SEV470M8X10.5"
)
