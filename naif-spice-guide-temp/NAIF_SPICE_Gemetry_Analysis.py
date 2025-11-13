import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os

# --- Configuration ---
# 1. Define the kernel path (assumes kernels are in the 'kernels' directory)
KERNEL_PATH = 'kernels'
META_KERNEL = os.path.join(KERNEL_PATH, 'naif0012.tls') 
PLANET_KERNEL = os.path.join(KERNEL_PATH, 'de430.bsp') 
KERNELS_TO_LOAD = [META_KERNEL, PLANET_KERNEL]

# 2. Define the bodies and calculation time frame
# Using NAIF integer IDs for planet barycenters (these work with de430.bsp)
# For actual spacecraft, mission-specific SPK kernels are required
TARGET = '4'         # Mars Barycenter (as proxy for Mars Express orbit)
OBSERVER = '1'       # Mercury Barycenter (as proxy for BepiColombo destination)
REFERENCE_FRAME = 'J2000'
CORRECTION = 'LT'    # Light time correction

START_DATE = '2020-JAN-01 00:00:00'
END_DATE = '2020-DEC-31 00:00:00'
TIME_STEP_DAYS = 7 # Calculate position weekly

# --- Main Function ---

def calculate_interspacecraft_distance():
    """
    Calculates the distance between a target and observer over a period of time.
    """
    print("--- Initializing SPICE Environment ---")
    try:
        # Load the kernels using the furnsh command
        for kernel in KERNELS_TO_LOAD:
            if os.path.exists(kernel):
                spice.furnsh(kernel)
                print(f"Loaded: {kernel}")
            else:
                print(f"Error: Kernel not found at {kernel}")
                return

        # Convert human-readable dates to SPICE Ephemeris Time (ET)
        et_start = spice.str2et(START_DATE)
        et_end = spice.str2et(END_DATE)

        # Create an array of ET times for calculation
        time_duration_sec = et_end - et_start
        steps = int((time_duration_sec / (3600 * 24)) / TIME_STEP_DAYS)
        et_array = np.linspace(et_start, et_end, steps)
        
        # Array to store results
        distances_km = []

        print(f"\n--- Calculating Distance between Mars (ID: {TARGET}) and Mercury (ID: {OBSERVER}) ---")
        
        for et in et_array:
            # spice.spkpos: Calculates the state (position and velocity) of a target
            # relative to an observer, in a given reference frame.
            state, light_time = spice.spkpos(
                TARGET, 
                et, 
                REFERENCE_FRAME, 
                CORRECTION, 
                OBSERVER
            )
            
            # The position vector is state[:3]. The distance is the magnitude (norm) of the vector.
            position_vector = state[:3]
            distance = spice.vnorm(position_vector) # Calculate the vector magnitude (distance in KM)
            distances_km.append(distance)
        
        print(f"Calculation complete. Found {len(distances_km)} data points.")
        
        # --- Visualization ---
        # Convert ET back to UTC for the plot X-axis
        utc_array = [spice.et2datetime(et) for et in et_array]

        plt.figure(figsize=(10, 6))
        plt.plot(utc_array, distances_km, label='Distance', color='#FF4500')
        
        plt.title(f'Inter-Planetary Distance (Mars to Mercury) 2020', fontsize=14)
        plt.xlabel('Date (UTC)', fontsize=12)
        plt.ylabel('Distance (km) [Log Scale]', fontsize=12)
        
        # Use log scale for clarity in large orbital changes
        plt.yscale('log') 
        
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.legend()
        plt.tight_layout()
        plt.savefig('spacecraft_distance_plot.png')
        print("\nPlot saved to spacecraft_distance_plot.png")

    except Exception as e:
        print(f"An error occurred during SPICE calculation: {e}")
        
    finally:
        # Unload kernels is crucial for resource management
        spice.kclear()
        print("\n--- SPICE Kernels Unloaded ---")


if __name__ == "__main__":
    calculate_interspacecraft_distance()