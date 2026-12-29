from labyak import LabJack
from labjack import ljm
        
def readAverageVoltage(
    LJdev,
    channelInt,
    inputRange=0.0,
    Nsamples=1000,
    ScanRate=10000,
    SettlingTime=10000,
    differential=False,
    neg_channel=None,
):
    if differential:
        if channelInt not in (0, 2, 4, 6, 8, 10, 12):
            raise ValueError(
                f"T7 differential positive channel must be even (0-12); got AIN{channelInt}"
            )
        neg_ch = (channelInt + 1) if neg_channel is None else neg_channel
        if neg_ch != channelInt + 1:
            raise ValueError(
                f"T7 base differential requires AIN{channelInt}_NEGATIVE_CH = {channelInt + 1}; got {neg_ch}"
            )
    else:
        neg_ch = 199  # single-ended (referenced to GND)

    # Configure T7 AIN negative channel and hardware Max/Min/Avg burst EF
    LJdev._command(f"AIN{channelInt}_NEGATIVE_CH", neg_ch)
    LJdev._command(f"AIN{channelInt}_RANGE",inputRange)
    LJdev._command(f"AIN{channelInt}_EF_INDEX", 3)          # 3 = Max, Min, Avg
    LJdev._command(f"AIN{channelInt}_EF_CONFIG_A", Nsamples)  # Number of samples
    LJdev._command(f"AIN{channelInt}_EF_CONFIG_D", ScanRate)  # Scan rate in Hz
    LJdev._command(f"AIN{channelInt}_SETTLING_US", SettlingTime)

    # Trigger burst acquisition and read the average
    avg_val = LJdev._query(f"AIN{channelInt}_EF_READ_A")
    return avg_val
    
def close_labjack(device: LabJack) -> None:
    """Stop any active stream and close the underlying LJM handle, if open."""
    if device is None:
        return

    handle = getattr(device, "handle", None)
    if handle is None:
        return

    stop = getattr(device, "stop", None)
    if callable(stop):
        try:
            stop()
        except Exception:
            pass

    try:
        ljm.close(handle)
    except Exception:
        pass
    finally:
        try:
            delattr(device, "handle")
        except AttributeError:
            pass
    
class MuxAIN:
    def __init__(self, labjack, SELECT_channels_LSBfirst):
        self.labjack = labjack;
        self.SELECT_channels_LSBfirst = SELECT_channels_LSBfirst;
        
    def read(self,channelInt,**kwargs):
        # first, toggle the FIO outputs to select the right channel of the mux
        NumSelects = len(self.SELECT_channels_LSBfirst)
        SelectCode = f"{channelInt:0{NumSelects}b}"
        binary_select = ''
        for n in range(NumSelects):
            self.labjack.digital.DOut(n,int(SelectCode[NumSelects-1-n]))
            binary_select += str(int(SelectCode[NumSelects-1-n]))
        
        avg_val = readAverageVoltage(self.labjack,channelInt,**kwargs)
                
        return avg_val