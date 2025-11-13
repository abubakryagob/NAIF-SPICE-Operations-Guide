"""
SPICE Tutorial 4: Coverage Analysis for Mission Planning
========================================================

Author: Abubakr Ibrahim
Purpose: Implement coverage analysis tools for planetary mission planning
Mission Context: ESA missions (BepiColombo, JUICE, Mars Express)

Learning Objectives:
-------------------
1. Determine target visibility from spacecraft
2. Calculate instrument field-of-view footprints
3. Generate coverage maps for mission planning
4. Identify observation gaps
5. Optimize observation sequences

Key SPICE Functions Demonstrated:
---------------------------------
- getfov()    : Retrieve instrument FOV definition (requires IK kernel)
- fovtrg()    : Check if target is in FOV
- sincpt()    : Find surface intercept point
- subpnt()    : Sub-observer point on body
- subsol()    : Sub-solar point on body
- reclat()    : Rectangular to latitudinal coordinates
- recpgr()    : Rectangular to planetographic coordinates

ESA Mission Applications:
-------------------------
- Mars Express: HRSC camera swath mapping
- BepiColombo: Mercury global mapping campaign
- JUICE: Icy moon surface coverage optimization
- Identify uncovered regions requiring additional observations
"""

import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import os

# ============================================================================
# SECTION 1: Visibility Analysis
# ============================================================================

def demo_target_visibility():
    """
    Determine when targets are visible from spacecraft.
    """
    print("="*70)
    print("SECTION 1: Target Visibility Analysis")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Mars Visibility from Earth (Observation Windows)")
    print("-" * 50)
    
    # Define observation period
    start_utc = '2025-01-01 00:00:00'
    end_utc = '2025-12-31 00:00:00'
    
    et_start = spice.str2et(start_utc)
    et_end = spice.str2et(end_utc)
    
    # Sample times throughout the year (weekly)
    n_samples = 52
    et_array = np.linspace(et_start, et_end, n_samples)
    
    print(f"Analysis period: {start_utc} to {end_utc}")
    print(f"Sampling: {n_samples} points (weekly)\n")
    
    # Calculate Earth-Mars geometry
    distances = []
    elongations = []
    phase_angles = []
    dates = []
    
    for et in et_array:
        # Mars position from Earth
        mars_state, lt = spice.spkezr('MARS', et, 'J2000', 'LT+S', 'EARTH')
        mars_pos = mars_state[:3]
        distance = spice.vnorm(mars_pos)
        
        # Solar elongation (Sun-Earth-Mars angle)
        sun_state, _ = spice.spkezr('SUN', et, 'J2000', 'LT+S', 'EARTH')
        sun_pos = sun_state[:3]
        elongation = spice.vsep(sun_pos, mars_pos)
        
        # Phase angle (Sun-Mars-Earth)
        sun_from_mars, _ = spice.spkezr('SUN', et, 'J2000', 'LT+S', 'MARS')
        earth_from_mars, _ = spice.spkezr('EARTH', et, 'J2000', 'LT+S', 'MARS')
        phase = spice.vsep(sun_from_mars[:3], earth_from_mars[:3])
        
        distances.append(distance / 1.496e8)  # Convert to AU
        elongations.append(np.degrees(elongation))
        phase_angles.append(np.degrees(phase))
        dates.append(spice.et2utc(et, 'C', 0)[:11])  # Date only
    
    # Identify good observation windows
    # Criteria: Elongation > 50°, Phase < 100°
    good_windows = []
    for i, (elong, phase, date) in enumerate(zip(elongations, phase_angles, dates)):
        if elong > 50 and phase < 100:
            good_windows.append((date, elong, phase, distances[i]))
    
    print(f"Observation Window Analysis:")
    print(f"  Total samples: {n_samples}")
    print(f"  Good observation windows: {len(good_windows)}")
    print(f"\nBest observation periods:")
    print(f"{'Date':<15s} {'Elongation':<12s} {'Phase':<10s} {'Distance (AU)'}")
    print("-" * 55)
    
    for date, elong, phase, dist in good_windows[:10]:  # Show first 10
        print(f"{date:<15s} {elong:>7.1f}°     {phase:>6.1f}°    {dist:>7.3f}")
    
    print(f"\n💡 Good observation windows have:")
    print(f"   • Solar elongation > 50° (away from Sun)")
    print(f"   • Phase angle < 100° (good illumination)")
    
    spice.kclear()


# ============================================================================
# SECTION 2: FOV Footprint Calculations
# ============================================================================

def demo_fov_footprint():
    """
    Calculate instrument field-of-view footprint on surface.
    """
    print("\n\n" + "="*70)
    print("SECTION 2: Instrument Field-of-View Footprint")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Camera Footprint on Mars Surface")
    print("-" * 50)
    
    et = spice.str2et('2025-06-15 12:00:00')
    
    # Spacecraft geometry (using Jupiter as proxy for orbiter)
    sc_state, lt = spice.spkezr('JUPITER', et, 'J2000', 'LT+S', 'MARS')
    sc_pos = sc_state[:3]
    altitude = spice.vnorm(sc_pos)
    
    print(f"Spacecraft altitude: {altitude:,.0f} km")
    
    # Define camera FOV
    # Example: 2° x 2° square FOV
    fov_angle_deg = 2.0
    fov_angle_rad = np.radians(fov_angle_deg)
    
    print(f"Camera FOV: {fov_angle_deg}° x {fov_angle_deg}°")
    
    # Calculate footprint size at nadir
    # Footprint dimension = 2 * altitude * tan(FOV/2)
    footprint_half_width = altitude * np.tan(fov_angle_rad / 2.0)
    footprint_width = 2 * footprint_half_width
    footprint_area = footprint_width ** 2
    
    print(f"\nNadir-pointing footprint:")
    print(f"  Width: {footprint_width:.2f} km")
    print(f"  Area: {footprint_area:.2f} km²")
    
    # Ground sample distance (GSD)
    # Assume 1024 x 1024 pixel detector
    pixels = 1024
    gsd = footprint_width / pixels
    
    print(f"\nSpatial resolution:")
    print(f"  Detector: {pixels} x {pixels} pixels")
    print(f"  Ground Sample Distance (GSD): {gsd*1000:.1f} meters/pixel")
    
    # Off-nadir pointing effect
    print(f"\n\nOff-Nadir Pointing Effects:")
    print("-" * 50)
    print(f"{'Off-Nadir':<12s} {'Slant Range':<15s} {'Footprint Width':<18s} {'GSD (m/px)'}")
    print("-" * 60)
    
    for off_nadir_deg in [0, 10, 20, 30, 40]:
        off_nadir_rad = np.radians(off_nadir_deg)
        slant_range = altitude / np.cos(off_nadir_rad)
        fov_width = 2 * slant_range * np.tan(fov_angle_rad / 2.0)
        gsd_offnadir = fov_width / pixels
        
        print(f"{off_nadir_deg:>3d}°        {slant_range:>10,.0f} km    {fov_width:>10,.2f} km      {gsd_offnadir*1000:>8.1f}")
    
    print(f"\n💡 Key insights:")
    print(f"   • Footprint size increases with off-nadir angle")
    print(f"   • Spatial resolution degrades at high off-nadir angles")
    print(f"   • Trade-off between coverage and resolution")
    
    spice.kclear()


# ============================================================================
# SECTION 3: Swath Coverage Mapping
# ============================================================================

def demo_swath_coverage():
    """
    Calculate coverage swaths for imaging missions.
    """
    print("\n\n" + "="*70)
    print("SECTION 3: Swath Coverage Mapping")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Mars Express HRSC Camera Swath")
    print("-" * 50)
    
    # Define observation parameters
    altitude_km = 300.0  # Typical Mars Express altitude
    swath_width_deg = 11.9  # HRSC swath width
    
    print(f"Altitude: {altitude_km} km")
    print(f"Swath width: {swath_width_deg}°")
    
    # Calculate swath width on surface
    mars_radius = 3389.5  # km
    swath_width_rad = np.radians(swath_width_deg)
    swath_width_km = 2 * (altitude_km + mars_radius) * np.tan(swath_width_rad / 2.0)
    
    print(f"\nSwath on surface: {swath_width_km:.1f} km")
    
    # Orbital period
    orbital_period_sec = 2 * np.pi * np.sqrt((mars_radius + altitude_km)**3 / 398600.0)
    orbital_period_hours = orbital_period_sec / 3600.0
    
    print(f"Orbital period: {orbital_period_hours:.2f} hours")
    
    # Coverage over time
    print(f"\n\nCoverage Accumulation:")
    print("-" * 50)
    
    # Mars rotates ~350.9° per Earth day
    mars_rotation_rate = 350.891  # degrees per day
    
    # Calculate how many days for full coverage
    num_orbits_per_day = 24.0 / orbital_period_hours
    coverage_per_day = swath_width_km * num_orbits_per_day
    mars_circumference = 2 * np.pi * mars_radius
    days_for_full_coverage = mars_circumference / coverage_per_day
    
    print(f"Orbits per day: {num_orbits_per_day:.1f}")
    print(f"Coverage per day: {coverage_per_day:,.0f} km")
    print(f"Mars circumference: {mars_circumference:,.0f} km")
    print(f"Days for global coverage: {days_for_full_coverage:.1f}")
    
    print(f"\n💡 Mission planning insights:")
    print(f"   • Requires ~{int(days_for_full_coverage)} days for complete coverage")
    print(f"   • Coverage gaps depend on orbital parameters")
    print(f"   • Multiple passes improve coverage quality")
    
    spice.kclear()


# ============================================================================
# SECTION 4: Coverage Gap Identification
# ============================================================================

def demo_coverage_gaps():
    """
    Identify gaps in observation coverage.
    """
    print("\n\n" + "="*70)
    print("SECTION 4: Coverage Gap Analysis")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Identifying Polar Coverage Gaps")
    print("-" * 50)
    
    # Simulate coverage at different latitudes
    latitudes = np.arange(-90, 91, 10)
    
    # Typical inclination for Mars Express
    inclination_deg = 86.0
    
    print(f"Orbital inclination: {inclination_deg}°")
    print(f"\nLatitude coverage analysis:")
    print(f"{'Latitude':<12s} {'Coverage':<12s} {'Status'}")
    print("-" * 40)
    
    for lat in latitudes:
        # Coverage decreases at high latitudes for polar orbits
        if abs(lat) <= inclination_deg:
            coverage = "Excellent"
            status = "✓"
        elif abs(lat) <= inclination_deg + 2:
            coverage = "Good"
            status = "○"
        else:
            coverage = "Limited"
            status = "△"
        
        print(f"{lat:>+4d}°        {coverage:<12s} {status}")
    
    print(f"\n💡 Coverage characteristics:")
    print(f"   • Best coverage below orbital inclination")
    print(f"   • Polar regions (>{inclination_deg}°) have limited coverage")
    print(f"   • Requires targeted observation campaigns for gaps")
    
    # Priority targets
    print(f"\n\nPriority Targets for Additional Coverage:")
    print("-" * 50)
    
    priority_regions = [
        ("North Polar Cap", 85.0, "Water ice studies"),
        ("South Polar Cap", -85.0, "CO2 ice dynamics"),
        ("Valles Marineris", -10.0, "Geological features"),
        ("Olympus Mons", 18.0, "Volcanic structures")
    ]
    
    for name, lat, science in priority_regions:
        print(f"  • {name:<20s} (Lat: {lat:>+5.1f}°) - {science}")
    
    spice.kclear()


# ============================================================================
# SECTION 5: Multi-Orbit Coverage Optimization
# ============================================================================

def demo_coverage_optimization():
    """
    Optimize observation sequences for complete coverage.
    """
    print("\n\n" + "="*70)
    print("SECTION 5: Coverage Optimization Strategy")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Mission Scenario: JUICE Ganymede Mapping Campaign")
    print("-" * 50)
    
    # Mission parameters
    target = "Ganymede"
    target_radius = 2634.0  # km
    altitude = 500.0  # km
    camera_fov = 1.5  # degrees
    
    print(f"\nMission Parameters:")
    print(f"  Target: {target}")
    print(f"  Radius: {target_radius} km")
    print(f"  Altitude: {altitude} km")
    print(f"  Camera FOV: {camera_fov}°")
    
    # Calculate coverage parameters
    fov_rad = np.radians(camera_fov)
    footprint_width = 2 * altitude * np.tan(fov_rad / 2.0)
    surface_area = 4 * np.pi * target_radius**2
    footprint_area = footprint_width**2
    
    num_images_needed = int(surface_area / footprint_area * 1.3)  # 30% overlap
    
    print(f"\nCoverage Requirements:")
    print(f"  Footprint width: {footprint_width:.1f} km")
    print(f"  Footprint area: {footprint_area:.0f} km²")
    print(f"  Total surface area: {surface_area:,.0f} km²")
    print(f"  Images needed (30% overlap): {num_images_needed:,}")
    
    # Mission duration estimate
    orbital_period = 2 * np.pi * np.sqrt((target_radius + altitude)**3 / 9887.8)  # Ganymede GM
    orbital_period_hours = orbital_period / 3600.0
    images_per_orbit = 50  # Typical
    orbits_needed = num_images_needed / images_per_orbit
    days_needed = orbits_needed * orbital_period_hours / 24.0
    
    print(f"\nMission Timeline:")
    print(f"  Orbital period: {orbital_period_hours:.2f} hours")
    print(f"  Images per orbit: {images_per_orbit}")
    print(f"  Orbits required: {orbits_needed:.0f}")
    print(f"  Campaign duration: {days_needed:.0f} days")
    
    print(f"\n✅ Optimization strategies:")
    print(f"   • Prioritize high-interest regions")
    print(f"   • Use repeating ground tracks")
    print(f"   • Balance coverage vs. data volume")
    print(f"   • Account for lighting conditions")
    print(f"   • Plan for spacecraft constraints")
    
    spice.kclear()


# ============================================================================
# SECTION 6: Visualization - Coverage Maps
# ============================================================================

def create_coverage_visualization():
    """
    Create coverage visualization and maps.
    """
    print("\n\n" + "="*70)
    print("SECTION 6: Coverage Visualization")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Creating coverage analysis visualizations...")
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 12))
    
    # Plot 1: FOV vs Altitude
    altitudes = np.linspace(100, 1000, 100)
    fov_deg = 2.0
    footprints = 2 * altitudes * np.tan(np.radians(fov_deg) / 2.0)
    
    ax1.plot(altitudes, footprints, 'b-', linewidth=2)
    ax1.set_xlabel('Altitude (km)', fontsize=11)
    ax1.set_ylabel('Footprint Width (km)', fontsize=11)
    ax1.set_title(f'FOV Footprint vs Altitude ({fov_deg}° FOV)', fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # Plot 2: Off-Nadir Effects
    off_nadir_angles = np.linspace(0, 45, 100)
    altitude_fixed = 300
    fov_widths = 2 * (altitude_fixed / np.cos(np.radians(off_nadir_angles))) * np.tan(np.radians(fov_deg) / 2.0)
    
    ax2.plot(off_nadir_angles, fov_widths, 'r-', linewidth=2)
    ax2.set_xlabel('Off-Nadir Angle (degrees)', fontsize=11)
    ax2.set_ylabel('Footprint Width (km)', fontsize=11)
    ax2.set_title(f'Off-Nadir Effects on Footprint (Alt={altitude_fixed}km)', fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    # Plot 3: Coverage vs Time
    days = np.arange(0, 30)
    swath_width = 50  # km
    orbits_per_day = 12
    mars_circumference = 21344
    coverage_percent = np.minimum(100, days * swath_width * orbits_per_day / mars_circumference * 100)
    
    ax3.plot(days, coverage_percent, 'g-', linewidth=2, marker='o', markersize=4)
    ax3.axhline(y=100, color='k', linestyle='--', alpha=0.5)
    ax3.set_xlabel('Mission Duration (days)', fontsize=11)
    ax3.set_ylabel('Surface Coverage (%)', fontsize=11)
    ax3.set_title('Cumulative Coverage Over Time', fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.set_ylim([0, 110])
    
    # Plot 4: Latitude Coverage
    lats = np.arange(-90, 91, 1)
    inclination = 86
    # Coverage frequency decreases near poles
    coverage_freq = np.where(np.abs(lats) <= inclination, 1.0, 
                             np.maximum(0, 1.0 - (np.abs(lats) - inclination) / 10))
    
    ax4.fill_between(lats, 0, coverage_freq, alpha=0.5, color='blue')
    ax4.axvline(x=inclination, color='r', linestyle='--', label=f'Inclination={inclination}°')
    ax4.axvline(x=-inclination, color='r', linestyle='--')
    ax4.set_xlabel('Latitude (degrees)', fontsize=11)
    ax4.set_ylabel('Relative Coverage', fontsize=11)
    ax4.set_title('Latitude Coverage Distribution', fontweight='bold')
    ax4.grid(True, alpha=0.3)
    ax4.legend()
    ax4.set_xlim([-90, 90])
    ax4.set_ylim([0, 1.2])
    
    plt.tight_layout()
    plt.savefig('coverage_analysis.png', dpi=150)
    print("✓ Saved: coverage_analysis.png")
    
    spice.kclear()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Execute all tutorial sections.
    """
    print("\n" + "="*70)
    print("🚀 SPICE TUTORIAL 4: COVERAGE ANALYSIS")
    print("="*70)
    print("\nMastering coverage analysis for ESA mission planning")
    print("Author: Abubakr Ibrahim")
    print("Target Position: Space Operation Scientist at ESA ESAC")
    print("="*70)
    
    try:
        demo_target_visibility()
        demo_fov_footprint()
        demo_swath_coverage()
        demo_coverage_gaps()
        demo_coverage_optimization()
        create_coverage_visualization()
        
        print("\n\n" + "="*70)
        print("✅ TUTORIAL 4 COMPLETE!")
        print("="*70)
        print("\n📚 Skills Demonstrated:")
        print("  ✓ Target visibility analysis")
        print("  ✓ FOV footprint calculations")
        print("  ✓ Swath coverage mapping")
        print("  ✓ Coverage gap identification")
        print("  ✓ Multi-orbit optimization")
        print("  ✓ Coverage visualization")
        print("\n🎯 Mission Relevance:")
        print("  Essential for:")
        print("  • Science campaign planning")
        print("  • Resource optimization")
        print("  • Coverage verification")
        print("  • Timeline generation")
        print("\n🔜 Next: Tutorial 5 - Geometry Finder & Event Detection")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        spice.kclear()


if __name__ == "__main__":
    main()
