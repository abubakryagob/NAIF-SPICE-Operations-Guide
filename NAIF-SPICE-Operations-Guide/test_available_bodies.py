#!/usr/bin/env python3
"""
Quick script to test what bodies are available in the loaded SPICE kernels
"""
import spiceypy as spice
import os

# Load the kernels
KERNEL_PATH = 'kernels'
META_KERNEL = os.path.join(KERNEL_PATH, 'naif0012.tls') 
PLANET_KERNEL = os.path.join(KERNEL_PATH, 'de430.bsp')

spice.furnsh(META_KERNEL)
spice.furnsh(PLANET_KERNEL)

print("Available bodies in de430.bsp:")
print("-" * 50)

# Common NAIF IDs for solar system bodies
bodies = {
    'SUN': 10,
    'MERCURY': 199,
    'VENUS': 299,
    'EARTH': 399,
    'MARS': 499,
    'JUPITER': 599,
    'SATURN': 699,
    'URANUS': 799,
    'NEPTUNE': 899,
    'PLUTO': 999,
    'MOON': 301,
}

test_time = spice.str2et('2025-JAN-01 00:00:00')

print("\nTesting which bodies have ephemeris data:")
for name, naif_id in bodies.items():
    try:
        state, _ = spice.spkpos(str(naif_id), test_time, 'J2000', 'NONE', '0')
        print(f"✓ {name} (ID: {naif_id}) - Available")
    except:
        print(f"✗ {name} (ID: {naif_id}) - Not available")

spice.kclear()
print("\n" + "=" * 50)
print("Note: Spacecraft kernels need to be downloaded separately")
print("from mission-specific archives at NAIF.")
