import math
from typing import Tuple

from ..labyakExtended import readAverageVoltage
from .LabJackReaderBase import LabJackReaderBase

SensorTable = {
    "ColdCathodeFRG": 0,
    "IonPump": 1,
    "IcarusEnclosure_AirTemp": 4,
    "IcarusEnclosure_RelHumid": 5,
    "1G106Ambient_AirTemp": 6,
    "1G106Ambient_RelHumid": 7,
}


def ColdCathodeFRG_conversion(volts):
    volt_offset = -547.0E-6
    VARIANRead = volts + volt_offset
    pressure_torr = 10.0 ** (1.667 * VARIANRead - 11.46)
    return pressure_torr


def IonPump_conversion(volts):
    p_min = 1.0e-9
    p_max = 1.0e-4
    pressure_torr = 10.0 ** (
        (volts / 10.0) * (math.log10(p_max) - math.log10(p_min)) + math.log10(p_min)
    )
    return pressure_torr


def SHT30_TempConversion(volts):
    return -66.875 + 72.917 * volts


def SHT30_RelHumidConversion(volts):
    return -12.5 + 41.667 * volts


class IcarusVacuumReader(LabJackReaderBase):
    CHANNELS: Tuple[Tuple[str, str], ...] = (
        ("cold_cathode_frg", "read_ColdCathodeFRG"),
        ("ion_pump", "read_IonPump"),
        ("enclosure_air_temp", "read_IcarusEnclosure_AirTemp"),
        ("enclosure_rel_humid", "read_IcarusEnclosure_RelHumid"),
        ("ambient_1g106_air_temp", "read_1G106Ambient_AirTemp"),
        ("ambient_1g106_rel_humid", "read_1G106Ambient_RelHumid"),
    )

    def __init__(self, LabJackID=440010624):
        super().__init__(LabJackID)

    def read_ColdCathodeFRG(self):
        return ColdCathodeFRG_conversion(
            readAverageVoltage(self.labjack, SensorTable["ColdCathodeFRG"])
        )

    def read_IonPump(self):
        return IonPump_conversion(
            readAverageVoltage(self.labjack, SensorTable["IonPump"])
        )

    def read_IcarusEnclosure_AirTemp(self):
        return SHT30_TempConversion(
            readAverageVoltage(self.labjack, SensorTable["IcarusEnclosure_AirTemp"])
        )

    def read_IcarusEnclosure_RelHumid(self):
        return SHT30_RelHumidConversion(
            readAverageVoltage(self.labjack, SensorTable["IcarusEnclosure_RelHumid"])
        )

    def read_1G106Ambient_AirTemp(self):
        return SHT30_TempConversion(
            readAverageVoltage(self.labjack, SensorTable["1G106Ambient_AirTemp"])
        )

    def read_1G106Ambient_RelHumid(self):
        return SHT30_RelHumidConversion(
            readAverageVoltage(self.labjack, SensorTable["1G106Ambient_RelHumid"])
        )