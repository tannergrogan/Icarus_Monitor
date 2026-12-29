from IcarusChamberTempReader import IcarusChamberTempReader
from IcarusVacuumReader import IcarusVacuumReader
from IcarusCryoReader import IcarusCryoReader
from IcarusCavityReader import IcarusCavityReader
from IcarusPNCLaserReader import IcarusPNCLaserReader
from MontanaInstrumentsReader import MontanaInstrumentsReader
from CompressorReader import CompressorReader

def main() -> None:  
    ICTR = IcarusChamberTempReader()
    # IVR = IcarusVacuumReader()
    # ICR = IcarusCryoReader()
    # ICavR = IcarusCavityReader()
    # IPLR = IcarusPNCLaserReader()
    # MIR = MontanaInstrumentsReader()
    # CoR = CompressorReader()
    
    print(ICTR.readTemp_Chamber_BackCenter())
    print(ICTR.readTemp_Chamber_FrontCenter())
    print(ICTR.readTemp_ColdHead_OutOfLoop())
    # print(IVR.read_ColdCathodeFRG())
    # print(IVR.read_IonPump())
    # print(IVR.read_IcarusEnclosure_AirTemp())
    # print(IVR.read_IcarusEnclosure_RelHumid())
    # print(IVR.read_1G106Ambient_AirTemp())
    # print(IVR.read_1G106Ambient_RelHumid())
    # print(ICR.read_PlatformOutOfLoop())
    # print(ICR.read_RadiationShield())
    
    # print(ICavR.read_IncidentPhotodiode())
    # print(ICavR.read_ReflectionPhotodiode())
    # print(ICavR.read_TransmissionPhotodiode())
    # print(ICavR.read_RAMError())
    # print(ICavR.read_PreciPZT())
    # print(ICavR.read_EOMvoltageDC())
    # print(ICavR.read_IntensityServoCorrection())
    
    # print(IPLR.read_DistroBoxTemp_BackLeft(),IPLR.read_DistroBoxTemp_BackRight())
    # print(IPLR.read_DistroBoxTemp_CenterLeft(),IPLR.read_DistroBoxTemp_Center(),IPLR.read_DistroBoxTemp_CenterRight())
    # print(IPLR.read_DistroBoxTemp_FrontLeft(),IPLR.read_DistroBoxTemp_FrontRight())
    # print(IPLR.read_PNCvoltFM_CavityTrans())
    # print(IPLR.read_PNCvoltFM_CavitySecondary())
    # print(IPLR.read_PNCvoltFM_Link1())
    
    # print(MIR.read_stage1_temperature())
    
    # print(CoR.get_low_pressure_dpc())
    # print(CoR.get_high_pressure_dpc())
    # print(CoR.get_helium_scroll_temperature())
    # print(CoR.get_helium_heat_exchange_temperature())
    # print(CoR.get_controller_temperature())
    # print(CoR.get_machine_status())
    # print(CoR.get_operation_point_1())
    # print(CoR.get_operation_point_2())
    # print(CoR.get_operation_point_3())
    # print(CoR.get_motor_running())
    # print(CoR.get_run_enable_main_motor())
    # print(CoR.get_fan_motor())
    # print(CoR.get_boost_mode_alarm())
    # print(CoR.get_running_hours())
    # print(CoR.get_motor_starts())
    

if __name__ == "__main__":
    main()