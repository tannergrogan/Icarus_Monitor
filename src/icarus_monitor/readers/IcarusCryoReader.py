from typing import Tuple

from ..labyakExtended import readAverageVoltage
from .LabJackReaderBase import LabJackReaderBase

SensorTable = {
    "PlatformOutOfLoop": 0,
    "RadiationShield": 2,
}


class IcarusCryoReader(LabJackReaderBase):
    CHANNELS: Tuple[Tuple[str, str], ...] = (
        ("platform_out_of_loop", "read_PlatformOutOfLoop"),
        ("radiation_shield", "read_RadiationShield"),
    )

    def __init__(self, LabJackID=470028724):
        super().__init__(LabJackID)

    def read_PlatformOutOfLoop(self):
        excitationCurrent = 10.0E-6
        volts = readAverageVoltage(
            self.labjack,
            channelInt=SensorTable["PlatformOutOfLoop"],
            differential=True,
            inputRange=0.1,
        )
        if volts < 0.01:
            volts = readAverageVoltage(
                self.labjack,
                channelInt=SensorTable["PlatformOutOfLoop"],
                differential=True,
                inputRange=0.01,
            )
        res = volts / excitationCurrent
        # return cernox_conversion_149960(res)
        return res

    def read_RadiationShield(self):
        excitationCurrent = 200.0E-6
        volts = readAverageVoltage(
            self.labjack,
            channelInt=SensorTable["RadiationShield"],
            differential=True,
            inputRange=0.1,
        )
        if volts < 0.01:
            volts = readAverageVoltage(
                self.labjack,
                channelInt=SensorTable["RadiationShield"],
                differential=True,
                inputRange=0.01,
            )
        res = volts / excitationCurrent
        # return pt100.resistance_to_celsius(res) + 273.14
        return res