import spiceypy as spice
import os

# Load kernels
KERNEL_PATH = 'kernels'
META_KERNEL = os.path.join(KERNEL_PATH, 'naif0012.tls')
PLANET_KERNEL = os.path.join(KERNEL_PATH, 'de430.bsp')

print("Loading kernels...")
spice.furnsh(META_KERNEL)
spice.furnsh(PLANET_KERNEL)

# Get coverage for Mars (ID 499)
print("\nChecking coverage for Mars Barycenter (ID 4) in de430.bsp...")

# Create a SPICE window to hold coverage information
coverage = spice.cell_double(2000)
spice.spkcov(PLANET_KERNEL, 4, coverage)
count = spice.wncard(coverage)

print(f"Number of coverage windows: {count}")

if count > 0:
    for i in range(count):
        # Get the bounds of each coverage window
        bounds = spice.wnfetd(coverage, i)
        start_et = bounds[0]
        end_et = bounds[1]
        
        # Convert to calendar dates
        start_utc = spice.et2utc(start_et, 'C', 0)
        end_utc = spice.et2utc(end_et, 'C', 0)
        
        print(f"\nWindow {i+1}:")
        print(f"  Start: {start_utc}")
        print(f"  End:   {end_utc}")

spice.kclear()
print("\nKernels unloaded.")
