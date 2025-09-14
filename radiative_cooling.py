import numpy as np
import matplotlib.pyplot as plt
# plt.rcParams['text.usetex'] = True

def compress(T1, P2, P1, R, cp):
    '''Adiabatic compression function
    args:
        T1 - Initial temperature before compression.
        P1 - Initial pressure before compression.
        P2 - Final pressure after compression.
    returns:
        T2 - Final temperature after cooling: passed into cool().
    '''
    T2 = T1 * (P2 / P1)**(R/cp)
    return T2

def cool(dqdp, cp, T2, P2):
    '''Radiative cooling function.
    args:
        dqdp - Heat transfer as a function of current pressure.
        cp - dq/dt at constant pressure.
        T2 - Initial temperature before cooling.
        P2 - Pressure at cooling: passed into dqdp(P2).
    returns:
        (T2 + del_T) - Final temperature after cooling.
    '''
    del_T = (dqdp) / cp # Should be negative
    # del_T = (dqdp * P2) / cp # Should be negative
    return T2 + del_T

# change in radiative cooling per pressure.
def dqdp(dqdp0, P2, coef):
    '''Radiative cooling per pressure [J kg^-1 hPa^-1]
    Args:
        dqdp0 - Initial guess for cooling.
        P2 - Pressure after compression.
        coef - Coefficient to scale pressure by.
    Returns:
        dq/dp at the current pressure.
    '''
    # dqdp0 -= P2 * coef
    # dqdp0 -= 1
    return dqdp0

def find_temp(arr, T=290):
    '''Find the x-index of temperature array for desired temp.'''
    return np.argmin(np.abs(arr - T))

if __name__ == '__main__':
    
    # Define the gas constants and initial conditions
    cp = 1004 # [J kg^-1 K^-1]
    P0 = 150 # [hPa]
    Pf = 900
    T0 = 210 # [K]
    Tf = 290 
    R = 287
    pressures = np.linspace(P0+1, Pf, (Pf-P0)) # step through each integer pressure
    temp_compress = np.zeros_like(pressures) # keep track of temp. at each pressure after compression
    temp_cool = np.zeros_like(pressures) # keep track of temp. at each pressure after cooling

    # The two Cooling parameters that will be changed to optimize the process!
    # dqdp0 = -37 # intial guess (averaged for now)
    dqdp0 = -.1 # intial guess (averaged for now)
    coef = 0.002
    
    T1 = T0 # for the first step
    P1 = P0

    dqdp_list = np.linspace(-0.01, -1, num=pressures.shape[0])
    final_temps = np.zeros_like(dqdp_list)
    for num, i in enumerate(dqdp_list):    
        for ind, p in enumerate(pressures):
            # Compression
            P2 = p # pressure AFTER compression! 
            T2 = compress(T1, P2, P1, R, cp)
            temp_compress[ind] = T2

            # Cooling
            dqdp1 = dqdp(i, P2=P2, coef=coef)
            Tc = cool(dqdp1, cp=cp, T2=T2, P2=P2)
            temp_cool[ind] = Tc

            # Reset previous values to current values
            # dqdp0 = dqdp1
            P1 = P2
            T1 = Tc
        final_temps[num] = Tc
        # plt.scatter(pressures, temp_compress, c='r', label='compressed temps', marker='.')
        # plt.scatter(pressures, temp_cool, c='b', label='cooled temps', marker='.')
        # plt.title(f'Final Temp: {T2}')
        # plt.legend()
        # plt.grid()
        # plt.show()
        # plt.close()

    min_ind = find_temp(final_temps)
    dqdp_list = dqdp_list
    plt.scatter(dqdp_list, final_temps, c='b', s=1, marker='.')
    plt.annotate(f'T={final_temps[min_ind]}\n dQ/dP={dqdp_list[min_ind]}', xy=(dqdp_list[min_ind], 290), xytext=(dqdp_list[min_ind], 290-35))
    plt.plot(dqdp_list[min_ind], 290, marker='*', c='r')
    title = r"$\frac{dQ}{dP}$"
    xunits = r"$\left[\frac{J}{K*kg}\right]$"
    plt.xlabel(title+' '+xunits, size=15)
    # plt.grid(which='both')
    plt.ylabel('Final Temperature [K]')
    plt.title('Final Temperature vs Cooling per Pressure')
    plt.tight_layout()
    plt.show()
    plt.close()