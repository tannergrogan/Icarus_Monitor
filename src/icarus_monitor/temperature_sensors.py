import numpy as np
import math

def MC65H303A_conversion(res=30.0e3):
    beta = 3936.0
    R25 = 30.0e3
    T0 = 298.0
    temp = 1.0/(1.0/T0 + math.log(res/R25) / beta) - 273.14
    return temp
    
def cernox_conversion_149960(resistance):
    
    """Convert measured Cernox sensor resistance to temperature.

    Converts resistance (serial number X149660) to temperature using the
    Lakeshore calibration polynomial fit (last updated Jan 11, 2024).

    Parameters
    ----------
    resistance : float or array_like
        Measured sensor resistance value(s). Must be strictly positive.

    Returns
    -------
    temperature : float or np.ndarray
        Calculated temperature value(s).
    """
    p = np.array([
        0.000645199915490019,
        -0.0318738617616504,
        0.725005645853663,
        -10.0321439590795,
        93.8657365714202,
        -622.93478243627,
        2980.12325017684,
        -10169.6811861587,
        23724.62081504,
        -35828.4473766582,
        55108.1844057759,
        -284727.843276778,
        1492058.75707186,
        -5056075.47971428,
        11695958.0229976,
        -19258516.5966131,
        22795755.3189784,
        -19071619.5333125,
        10743064.1711856,
        -3662561.44624711,
        571407.98342573,
    ], dtype=np.float64)

    r = np.asarray(resistance, dtype=np.float64)
    log_r = np.log10(r)
    temperature = 10.0 ** np.polyval(p, log_r)

    if np.ndim(resistance) == 0:
        return float(temperature)
    return temperature