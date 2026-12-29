from typing import Tuple

from ..labyakExtended import MuxAIN
from ..temperature_sensors import MC65H303A_conversion
from .LabJackReaderBase import LabJackReaderBase

ThermistorTable = {
    "Chamber_FrontLeft": 2,
    "Chamber_MidLeft": 3,
    "Chamber_BackLeft": 4,
    "Chamber_BackCenter": 5,
    "Chamber_FrontCenter": 6,
    "Chamber_BackRight": 7,
    "Chamber_MidRight": 0,
    "Chamber_FrontRight": 1,
    "CoolingWater_Outlet": 8,
    "CoolingWater_Inlet": 9,
    "ColdHead_OutOfLoop": 10,
}

class IcarusChamberTempReader(LabJackReaderBase):
    
    CHANNELS: Tuple[Tuple[str, str], ...] = (
        ("temp_front_left", "readTemp_Chamber_FrontLeft"),
        ("temp_mid_left", "readTemp_Chamber_MidLeft"),
        ("temp_back_left", "readTemp_Chamber_BackLeft"),
        ("temp_back_center", "readTemp_Chamber_BackCenter"),
        ("temp_front_center", "readTemp_Chamber_FrontCenter"),
        ("temp_back_right", "readTemp_Chamber_BackRight"),
        ("temp_mid_right", "readTemp_Chamber_MidRight"),
        ("temp_front_right", "readTemp_Chamber_FrontRight"),
        ("cooling_water_outlet", "readTemp_CoolingWater_Outlet"),
        ("cooling_water_inlet", "readTemp_CoolingWater_Inlet"),
        ("cold_head_out_of_loop", "readTemp_ColdHead_OutOfLoop"),
    )

    def __init__(self, LabJackID=470022139, SELchannels=None):
        super().__init__(LabJackID)
        self.SELchannels = SELchannels if SELchannels is not None else [f"FIO{i}" for i in range(4)]
        self.MuxAIN = MuxAIN(self.labjack, self.SELchannels)

    def readTemp_Chamber_FrontLeft(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_FrontLeft"]) / 10e-6)

    def readTemp_Chamber_MidLeft(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_MidLeft"]) / 10e-6)

    def readTemp_Chamber_BackLeft(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_BackLeft"]) / 10e-6)

    def readTemp_Chamber_BackCenter(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_BackCenter"]) / 10e-6)

    def readTemp_Chamber_FrontCenter(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_FrontCenter"]) / 10e-6)

    def readTemp_Chamber_BackRight(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_BackRight"]) / 10e-6)

    def readTemp_Chamber_MidRight(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_MidRight"]) / 10e-6)

    def readTemp_Chamber_FrontRight(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["Chamber_FrontRight"]) / 10e-6)

    def readTemp_CoolingWater_Outlet(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["CoolingWater_Outlet"]) / 10e-6)

    def readTemp_CoolingWater_Inlet(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["CoolingWater_Inlet"]) / 10e-6)

    def readTemp_ColdHead_OutOfLoop(self):
        return MC65H303A_conversion(self.MuxAIN.read(ThermistorTable["ColdHead_OutOfLoop"]) / 10e-6)