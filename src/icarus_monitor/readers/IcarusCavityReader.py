from typing import Tuple

from ..labyakExtended import readAverageVoltage
from .LabJackReaderBase import LabJackReaderBase

SensorTable = {
    "IncidentPhotodiode": 0,
    "ReflectionPhotodiode": 2,
    "TransmissionPhotodiode": 4,
    "RAMError": 6,
    "PreciPZT": 8,
    "EOMvoltageDC": 10,
    "IntensityServoCorrection": 12,
}


class IcarusCavityReader(LabJackReaderBase):
    CHANNELS: Tuple[Tuple[str, str], ...] = (
        ("incident_photodiode", "read_IncidentPhotodiode"),
        ("reflection_photodiode", "read_ReflectionPhotodiode"),
        ("transmission_photodiode", "read_TransmissionPhotodiode"),
        ("ram_error", "read_RAMError"),
        ("preci_pzt", "read_PreciPZT"),
        ("eom_voltage_dc", "read_EOMvoltageDC"),
        ("intensity_servo_correction", "read_IntensityServoCorrection"),
    )

    def __init__(self, LabJackID="192.168.0.53", Connection="Ethernet"):
        super().__init__(LabJackID)
        self.Connection = Connection
        # DevID = 470018954

    def read_IncidentPhotodiode(self):
        volts = -1.0 * readAverageVoltage(
            self.labjack, channelInt=SensorTable["IncidentPhotodiode"], differential=True
        )
        return volts

    def read_ReflectionPhotodiode(self):
        volts = readAverageVoltage(
            self.labjack, channelInt=SensorTable["ReflectionPhotodiode"], differential=True
        )
        return volts

    def read_TransmissionPhotodiode(self):
        volts = readAverageVoltage(
            self.labjack, channelInt=SensorTable["TransmissionPhotodiode"], differential=True
        )
        return volts

    def read_RAMError(self):
        volts = readAverageVoltage(
            self.labjack, channelInt=SensorTable["RAMError"], differential=True
        )
        return volts

    def read_PreciPZT(self):
        volts = readAverageVoltage(
            self.labjack, channelInt=SensorTable["PreciPZT"], differential=True
        )
        return volts

    def read_EOMvoltageDC(self):
        volts = readAverageVoltage(
            self.labjack, channelInt=SensorTable["EOMvoltageDC"], differential=True
        )
        return volts

    def read_IntensityServoCorrection(self):
        volts = readAverageVoltage(
            self.labjack, channelInt=SensorTable["IntensityServoCorrection"], differential=True
        )
        return volts