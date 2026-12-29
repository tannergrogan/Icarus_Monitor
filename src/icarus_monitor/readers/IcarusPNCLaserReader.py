from typing import Tuple

from ..labyakExtended import readAverageVoltage
from ..temperature_sensors import MC65H303A_conversion
from .LabJackReaderBase import LabJackReaderBase

SensorTable = {
    "DistroBoxTemp_BackLeft": [0, 1],
    "DistroBoxTemp_CenterLeft": [1, 2],
    "DistroBoxTemp_FrontLeft": [2, 3],
    "DistroBoxTemp_Center": [3, 4],
    "DistroBoxTemp_FrontRight": [4, 5],
    "DistroBoxTemp_CenterRight": [5, 6],
    "DistroBoxTemp_BackRight": 6,
    "PNCvoltFM_CavityTrans": 7,
    "PNCvoltFM_CavitySecondary": 8,
    "PNCvoltFM_Link1": 9,
}


class IcarusPNCLaserReader(LabJackReaderBase):
    CHANNELS: Tuple[Tuple[str, str], ...] = (
        ("distro_box_temp_back_left", "read_DistroBoxTemp_BackLeft"),
        ("distro_box_temp_center_left", "read_DistroBoxTemp_CenterLeft"),
        ("distro_box_temp_front_left", "read_DistroBoxTemp_FrontLeft"),
        ("distro_box_temp_center", "read_DistroBoxTemp_Center"),
        ("distro_box_temp_front_right", "read_DistroBoxTemp_FrontRight"),
        ("distro_box_temp_center_right", "read_DistroBoxTemp_CenterRight"),
        ("distro_box_temp_back_right", "read_DistroBoxTemp_BackRight"),
        ("volt_fm_cavity_trans", "read_PNCvoltFM_CavityTrans"),
        ("volt_fm_cavity_secondary", "read_PNCvoltFM_CavitySecondary"),
        ("volt_fm_link1", "read_PNCvoltFM_Link1"),
    )

    def __init__(self, LabJackID="192.168.0.54", Connection="Ethernet"):
        super().__init__(LabJackID)
        self.Connection = Connection
        # DevID = 470018830

    def read_DistroBoxTemp_BackLeft(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_BackLeft"][0])
        V2 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_BackLeft"][1])
        volts = V1 - V2
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_DistroBoxTemp_CenterLeft(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_CenterLeft"][0])
        V2 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_CenterLeft"][1])
        volts = V1 - V2
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_DistroBoxTemp_FrontLeft(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_FrontLeft"][0])
        V2 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_FrontLeft"][1])
        volts = V1 - V2
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_DistroBoxTemp_Center(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_Center"][0])
        V2 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_Center"][1])
        volts = V1 - V2
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_DistroBoxTemp_FrontRight(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_FrontRight"][0])
        V2 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_FrontRight"][1])
        volts = V1 - V2
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_DistroBoxTemp_CenterRight(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_CenterRight"][0])
        V2 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_CenterRight"][1])
        volts = V1 - V2
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_DistroBoxTemp_BackRight(self):
        ExcitationCurrent = 10.0E-6
        V1 = readAverageVoltage(self.labjack, channelInt=SensorTable["DistroBoxTemp_BackRight"])
        volts = V1
        return MC65H303A_conversion(volts / ExcitationCurrent)

    def read_PNCvoltFM_CavityTrans(self):
        return readAverageVoltage(self.labjack, channelInt=SensorTable["PNCvoltFM_CavityTrans"])

    def read_PNCvoltFM_CavitySecondary(self):
        return readAverageVoltage(self.labjack, channelInt=SensorTable["PNCvoltFM_CavitySecondary"])

    def read_PNCvoltFM_Link1(self):
        return readAverageVoltage(self.labjack, channelInt=SensorTable["PNCvoltFM_Link1"])