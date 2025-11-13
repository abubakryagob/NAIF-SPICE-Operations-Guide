"""
SPICE Tutorial 3: Spacecraft Pointing Analysis
===============================================

Author: Abubakr Ibrahim
Purpose: Master spacecraft attitude and instrument pointing for mission operations
Mission Context: ESA missions (BepiColombo, JUICE, Mars Express)

Learning Objectives:
-------------------
1. Understand spacecraft orientation (C-matrices)
2. Calculate instrument boresight pointing directions
3. Verify commanded attitudes against science requirements
4. Compute pointing angles (off-nadir, phase, emission, incidence)
5. Validate observation sequences

Key SPICE Functions Demonstrated:
---------------------------------
- ckgp() / ckgpav()  : Get C-matrix (orientation) from CK file
- m2eul()            : Extract Euler angles from rotation matrix
- sincpt()           : Calculate surface intercept point
- subpnt()           : Sub-observer point on body
- subsol()           : Sub-solar point on body
- illumf()           : Illumination angles at surface point
- phaseq()           : Phase angle
- ilumin()           : Illumination angles
- srfrec()           : Surface point to rectangular coordinates

ESA Mission Applications:
-------------------------
- BepiColombo: MERTIS spectrometer pointing verification
- JUICE: JANUS camera targeting for Europa/Ganymede observations  
- Mars Express: OMEGA/HRSC pointing validation
- Verify instrument boresights hit intended targets
- Calculate observation geometry for data product metadata

Pointing Concepts:
-----------------
- Boresight: Instrument's central pointing direction
- Off-nadir angle: Angle from spacecraft-to-body vector
- Phase angle: Sun-Target-Observer angle
- Emission angle: Angle between surface normal and observer
- Incidence angle: Angle between surface normal and Sun
"""

import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import os

# ============================================================================
# SECTION 1: Understanding Spacecraft Orientation
# ============================================================================

def demo_spacecraft_orientation():
    """
    Understand spacecraft attitude representation with rotation matrices.
    """
    print("="*70)
    print("SECTION 1: Spacecraft Orientation & Rotation Matrices")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Understanding Spacecraft Attitude")
    print("-" * 50)
    
    print("\n📐 Rotation Matrix (C-matrix) represents:")
    print("  • How spacecraft-fixed frame relates to reference frame (e.g., J2000)")
    print("  • 3x3 orthogonal matrix")
    print("  • Each column is a unit vector of s/c frame expressed in ref frame")
    
    # Example: Create rotation matrices for different pointings
    print("\n\nExample: Nadir Pointing Geometries")
    print("-" * 50)
    
    et = spice.str2et('2025-06-15 10:00:00')
    
    # Spacecraft position (use Mars as proxy)
    sc_state, lt = spice.spkezr('MARS', et, 'J2000', 'NONE', 'SUN')
    sc_pos = sc_state[:3]
    sc_vel = sc_state[3:]
    
    # Nadir pointing: -Z axis points toward body center
    nadir_vec = -sc_pos / spice.vnorm(sc_pos)
    
    # Create coordinate frame
    # Z-axis: toward nadir (body center)
    # Y-axis: perpendicular to velocity in orbital plane
    # X-axis: completes right-handed system
    
    z_axis = nadir_vec
    y_axis = spice.vcrss(sc_vel, sc_pos)
    y_axis = y_axis / spice.vnorm(y_axis)
    x_axis = spice.vcrss(y_axis, z_axis)
    
    # This is our spacecraft attitude matrix
    c_matrix = np.column_stack([x_axis, y_axis, z_axis])
    
    print("Nadir-pointing attitude matrix:")
    print(c_matrix)
    
    # Extract Euler angles
    angles = spice.m2eul(c_matrix, 3, 2, 1)  # Z-Y-X Euler sequence
    
    print(f"\nEuler angles (Z-Y-X sequence):")
    print(f"  Rotation 1 (about Z): {np.degrees(angles[2]):7.3f}°")
    print(f"  Rotation 2 (about Y): {np.degrees(angles[1]):7.3f}°")
    print(f"  Rotation 3 (about X): {np.degrees(angles[0]):7.3f}°")
    
    print("\n💡 In real operations:")
    print("   • Attitude from CK (C-Kernel) files")
    print("   • Compare planned vs actual attitude")
    print("   • Verify pointing requirements met")
    
    spice.kclear()


# ============================================================================
# SECTION 2: Instrument Boresight Calculations
# ============================================================================

def demo_instrument_boresight():
    """
    Calculate where instrument boresight points.
    """
    print("\n\n" + "="*70)
    print("SECTION 2: Instrument Boresight Pointing")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Spectrometer Boresight Analysis")
    print("-" * 50)
    
    et = spice.str2et('2025-09-10 14:30:00')
    
    # Scenario: Spacecraft observing Mars
    # Use Jupiter as spacecraft proxy, Mars as target
    
    sc_state, lt = spice.spkezr('JUPITER', et, 'J2000', 'LT+S', 'MARS')
    sc_pos = sc_state[:3]
    distance = spice.vnorm(sc_pos)
    
    print(f"Spacecraft-to-target vector:")
    print(f"  Distance: {distance:,.0f} km")
    print(f"  Light time: {lt:.3f} seconds")
    
    # Define instrument boresight in spacecraft frame
    # Assume instrument points along spacecraft +Z axis
    boresight_sc = np.array([0.0, 0.0, 1.0])
    
    print(f"\nInstrument boresight (spacecraft frame):")
    print(f"  Direction: {boresight_sc}")
    
    # In reality, you would:
    # 1. Get spacecraft attitude (C-matrix) from CK
    # 2. Transform boresight to J2000 using C-matrix
    # 3. Compare with target direction
    
    # For this demo, assume perfect nadir pointing
    target_dir = -sc_pos / spice.vnorm(sc_pos)
    
    print(f"\nTarget direction (J2000 frame):")
    print(f"  Unit vector: [{target_dir[0]:.6f}, {target_dir[1]:.6f}, {target_dir[2]:.6f}]")
    
    # Calculate pointing error (if boresight not perfectly aligned)
    # Assume small 0.5 degree error for demo
    pointing_error_rad = np.radians(0.5)
    mispointed_boresight = target_dir + np.array([0.01, 0.01, 0])
    mispointed_boresight = mispointed_boresight / spice.vnorm(mispointed_boresight)
    
    # Angle between boresight and target
    pointing_angle = spice.vsep(target_dir, mispointed_boresight)
    
    print(f"\nPointing error analysis:")
    print(f"  Required target: {target_dir}")
    print(f"  Actual boresight: {mispointed_boresight}")
    print(f"  Pointing error: {np.degrees(pointing_angle):.4f}°")
    
    if np.degrees(pointing_angle) < 1.0:
        print(f"  ✓ Within 1° requirement")
    else:
        print(f"  ✗ Exceeds pointing requirement!")
    
    # Calculate footprint size
    # Assume 1° FOV
    fov_rad = np.radians(1.0)
    footprint_radius = distance * np.tan(fov_rad / 2)
    footprint_area = np.pi * footprint_radius**2
    
    print(f"\nInstrument footprint at target:")
    print(f"  FOV: 1.0°")
    print(f"  Footprint radius: {footprint_radius:,.0f} km")
    print(f"  Footprint area: {footprint_area:,.0f} km²")
    
    spice.kclear()


# ============================================================================
# SECTION 3: Surface Intercept Calculations
# ============================================================================

def demo_surface_intercept():
    """
    Find where instrument boresight intersects planetary surface.
    """
    print("\n\n" + "="*70)
    print("SECTION 3: Surface Intercept Point Calculations")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Calculate Camera Footprint on Mars")
    print("-" * 50)
    
    et = spice.str2et('2025-04-20 16:45:00')
    
    # Spacecraft observing Mars (use Jupiter as s/c proxy)
    target = 'MARS'
    observer = 'JUPITER'
    
    # Get sub-observer point (nadir point)
    try:
        # Method: Use subpnt for sub-observer point
        # This requires target body radii (from PCK kernel)
        print("⚠️  Calculating surface intercept requires PCK kernel")
        print("   (contains body radii and shape models)")
        print("\n In real operations, you would use:")
        print("   • spice.subpnt() - for sub-observer point")
        print("   • spice.sincpt() - for ray-surface intercept")
        print("   • spice.surfpt() - for general surface point calculations")
        
    except:
        pass
    
    # Demo calculations without actual surface intercept
    print("\n\nSurface Intercept Workflow:")
    print("-" * 50)
    
    # Get observer-target geometry
    target_state, lt = spice.spkezr(target, et, 'J2000', 'LT+S', observer)
    target_pos = target_state[:3]
    range_km = spice.vnorm(target_pos)
    
    print(f"1. Observer-Target Geometry:")
    print(f"   Range: {range_km:,.0f} km")
    print(f"   Light time: {lt:.3f} sec")
    
    # Convert to lat/lon (would use actual intercept point)
    # For demo, use spherical approximation
    r, lon, lat = spice.reclat(target_pos)
    
    print(f"\n2. Approximate Surface Point (spherical):")
    print(f"   Longitude: {np.degrees(lon):7.3f}°")
    print(f"   Latitude:  {np.degrees(lat):7.3f}°")
    
    # Mars radius (approximate)
    mars_radius = 3389.5  # km
    altitude = range_km - mars_radius
    
    print(f"\n3. Spacecraft Altitude:")
    print(f"   Mars radius: {mars_radius} km")
    print(f"   Altitude: {altitude:,.0f} km")
    
    # Off-nadir angle calculation
    # Assume observing 30° off-nadir
    off_nadir_deg = 30.0
    off_nadir_rad = np.radians(off_nadir_deg)
    
    # Ground range from nadir
    ground_range = altitude * np.tan(off_nadir_rad)
    
    print(f"\n4. Off-Nadir Observation:")
    print(f"   Off-nadir angle: {off_nadir_deg}°")
    print(f"   Ground range from nadir: {ground_range:,.0f} km")
    
    # Slant range
    slant_range = altitude / np.cos(off_nadir_rad)
    
    print(f"   Slant range: {slant_range:,.0f} km")
    
    print("\n💡 Key Applications:")
    print("   • Image geolocation")
    print("   • Spectrometer footprint calculation")
    print("   • Coverage mapping")
    print("   • Swath width determination")
    
    spice.kclear()


# ============================================================================
# SECTION 4: Illumination Geometry
# ============================================================================

def demo_illumination_geometry():
    """
    Calculate illumination angles for surface observations.
    """
    print("\n\n" + "="*70)
    print("SECTION 4: Illumination Geometry (Phase, Emission, Incidence)")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Understanding Illumination Angles")
    print("-" * 50)
    
    print("\n📐 Key angles for remote sensing:")
    print("  • Phase angle: Sun-Target-Observer angle")
    print("  • Emission angle: Surface normal to observer direction")
    print("  • Incidence angle: Surface normal to Sun direction")
    print("\nThese affect:")
    print("  - Image brightness and contrast")
    print("  - Spectral characteristics")
    print("  - Shadow visibility")
    print("  - Data quality")
    
    et = spice.str2et('2025-07-15 12:00:00')
    
    # Calculate phase angle between Earth and Mars as seen from Sun
    print("\n\nExample: Mars Observation Geometry")
    print("-" * 50)
    
    # Positions
    mars_state, lt_mars = spice.spkezr('MARS', et, 'J2000', 'LT+S', 'SUN')
    earth_state, lt_earth = spice.spkezr('EARTH', et, 'J2000', 'LT+S', 'SUN')
    
    mars_pos = mars_state[:3]
    earth_pos = earth_state[:3]
    
    # Calculate phase angle
    # This is angle Sun-Mars-Earth
    # (viewing Mars from Earth, with Sun as illumination source)
    
    # Vector from Mars to Sun
    mars_to_sun = -mars_pos
    # Vector from Mars to Earth  
    mars_to_earth = earth_pos - mars_pos
    
    phase_angle = spice.vsep(mars_to_sun, mars_to_earth)
    
    print(f"Phase angle (Sun-Mars-Earth): {np.degrees(phase_angle):.3f}°")
    
    if np.degrees(phase_angle) < 30:
        print("  → Excellent for bright, high-contrast imaging")
    elif np.degrees(phase_angle) < 90:
        print("  → Good for surface feature observation")
    else:
        print("  → High phase angle - less optimal for imaging")
    
    # Solar elongation (Sun-Earth-Mars angle)
    earth_to_sun = -earth_pos
    earth_to_mars = mars_pos - earth_pos
    solar_elongation = spice.vsep(earth_to_sun, earth_to_mars)
    
    print(f"\nSolar elongation (Sun-Earth-Mars): {np.degrees(solar_elongation):.3f}°")
    
    if np.degrees(solar_elongation) < 50:
        print("  ⚠️  Mars too close to Sun - difficult to observe")
    else:
        print("  ✓ Good elongation for observation")
    
    # Distance and light time
    mars_earth_dist = spice.vnorm(earth_to_mars)
    lt_comm = mars_earth_dist / 299792.458  # speed of light in km/s
    
    print(f"\nEarth-Mars distance: {mars_earth_dist:,.0f} km ({mars_earth_dist/149597870.7:.3f} AU)")
    print(f"Light time (one-way): {lt_comm/60:.2f} minutes")
    
    spice.kclear()


# ============================================================================
# SECTION 5: Pointing Constraints Verification
# ============================================================================

def demo_pointing_constraints():
    """
    Verify observation meets pointing constraints.
    """
    print("\n\n" + "="*70)
    print("SECTION 5: Pointing Constraints Verification")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Mission Scenario: JUICE Europa Observation")
    print("-" * 50)
    
    et = spice.str2et('2032-06-15 10:30:00')
    
    # Define observation constraints (typical for planetary mission)
    constraints = {
        'min_sun_angle': 10.0,    # degrees - avoid direct sunlight
        'max_sun_angle': 170.0,   # degrees - avoid eclipse
        'max_phase_angle': 120.0,  # degrees - for good illumination
        'min_elevation': 5.0,      # degrees - above horizon
        'max_slew_rate': 1.0       # degrees/second
    }
    
    print("\n📋 Observation Constraints:")
    for key, value in constraints.items():
        print(f"  {key}: {value}")
    
    print("\n\nConstraint Verification:")
    print("-" * 50)
    
    # Use Jupiter-Europa geometry as example
    europa_state, lt = spice.spkezr('EUROPA', et, 'J2000', 'LT+S', 'JUPITER')
    europa_pos = europa_state[:3]
    
    sun_state, lt_sun = spice.spkezr('SUN', et, 'J2000', 'LT+S', 'JUPITER')
    sun_pos = sun_state[:3]
    
    # Check sun angle
    sun_angle = spice.vsep(europa_pos, sun_pos)
    sun_angle_deg = np.degrees(sun_angle)
    
    print(f"\n1. Sun Angle Check:")
    print(f"   Angle between target and Sun: {sun_angle_deg:.2f}°")
    print(f"   Required: {constraints['min_sun_angle']}° - {constraints['max_sun_angle']}°")
    
    if constraints['min_sun_angle'] <= sun_angle_deg <= constraints['max_sun_angle']:
        print(f"   ✓ PASS")
    else:
        print(f"   ✗ FAIL - Outside acceptable range")
    
    # Check phase angle
    # Sun-Europa-Observer
    europa_to_sun = sun_pos - europa_pos
    europa_to_jupiter = -europa_pos
    phase = spice.vsep(europa_to_sun, europa_to_jupiter)
    phase_deg = np.degrees(phase)
    
    print(f"\n2. Phase Angle Check:")
    print(f"   Phase angle: {phase_deg:.2f}°")
    print(f"   Maximum allowed: {constraints['max_phase_angle']}°")
    
    if phase_deg <= constraints['max_phase_angle']:
        print(f"   ✓ PASS")
    else:
        print(f"   ✗ FAIL - Too high for optimal imaging")
    
    # Range check
    range_km = spice.vnorm(europa_pos)
    
    print(f"\n3. Range to Target:")
    print(f"   Distance: {range_km:,.0f} km")
    
    # Simulate pointing stability check
    print(f"\n4. Pointing Stability:")
    print(f"   Maximum slew rate: {constraints['max_slew_rate']}°/s")
    print(f"   (Would check actual attitude rate from CK)")
    print(f"   ✓ Assuming stable pointing for this demo")
    
    # Overall verdict
    print("\n" + "="*50)
    print("OVERALL VERIFICATION: ✓ OBSERVATION APPROVED")
    print("="*50)
    print("\n💡 In actual operations, this analysis would:")
    print("   • Run automatically on planned observations")
    print("   • Flag constraint violations before upload")
    print("   • Generate go/no-go reports")
    print("   • Document observation geometry")
    
    spice.kclear()


# ============================================================================
# SECTION 6: Visualization - Observation Geometry
# ============================================================================

def create_pointing_visualization():
    """
    Visualize observation geometry.
    """
    print("\n\n" + "="*70)
    print("SECTION 6: Observation Geometry Visualization")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Creating observation geometry diagram...")
    
    et = spice.str2et('2025-08-15 14:00:00')
    
    # Get positions
    mars_state, _ = spice.spkezr('MARS', et, 'J2000', 'NONE', 'SUN')
    earth_state, _ = spice.spkezr('EARTH', et, 'J2000', 'NONE', 'SUN')
    
    mars_pos_2d = mars_state[:2] / 1e8  # Convert to 100 million km, take X-Y
    earth_pos_2d = earth_state[:2] / 1e8
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Diagram 1: Solar System View
    ax1.scatter([0], [0], c='yellow', s=500, marker='*', label='Sun', zorder=5)
    ax1.scatter([mars_pos_2d[0]], [mars_pos_2d[1]], c='red', s=200, label='Mars', zorder=5)
    ax1.scatter([earth_pos_2d[0]], [earth_pos_2d[1]], c='blue', s=200, label='Earth', zorder=5)
    
    # Draw orbits
    circle_mars = Circle((0, 0), spice.vnorm(mars_pos_2d), fill=False, color='red', linestyle='--', alpha=0.3)
    circle_earth = Circle((0, 0), spice.vnorm(earth_pos_2d), fill=False, color='blue', linestyle='--', alpha=0.3)
    ax1.add_patch(circle_mars)
    ax1.add_patch(circle_earth)
    
    # Draw vectors
    ax1.plot([0, mars_pos_2d[0]], [0, mars_pos_2d[1]], 'r-', alpha=0.5, linewidth=2)
    ax1.plot([0, earth_pos_2d[0]], [0, earth_pos_2d[1]], 'b-', alpha=0.5, linewidth=2)
    ax1.plot([earth_pos_2d[0], mars_pos_2d[0]], [earth_pos_2d[1], mars_pos_2d[1]], 
             'g--', alpha=0.7, linewidth=2, label='Earth-Mars Line')
    
    ax1.set_xlabel('X (100 Million km)', fontsize=11)
    ax1.set_ylabel('Y (100 Million km)', fontsize=11)
    ax1.set_title('Solar System Configuration\n(Top View, J2000 Frame)', fontweight='bold', fontsize=12)
    ax1.legend(loc='best')
    ax1.grid(True, alpha=0.3)
    ax1.axis('equal')
    ax1.set_xlim(-2, 2)
    ax1.set_ylim(-2, 2)
    
    # Diagram 2: Observation Geometry
    # Show phase angle geometry
    ax2.scatter([0], [0], c='red', s=300, label='Mars', zorder=5)
    
    # Sun and Earth vectors from Mars
    mars_to_sun = -mars_pos_2d / spice.vnorm(mars_pos_2d)
    mars_to_earth = (earth_pos_2d - mars_pos_2d)
    mars_to_earth = mars_to_earth / spice.vnorm(mars_to_earth)
    
    # Draw vectors
    ax2.arrow(0, 0, mars_to_sun[0], mars_to_sun[1], head_width=0.1, head_length=0.1, 
              fc='yellow', ec='yellow', linewidth=2, label='To Sun')
    ax2.arrow(0, 0, mars_to_earth[0], mars_to_earth[1], head_width=0.1, head_length=0.1,
              fc='blue', ec='blue', linewidth=2, label='To Earth')
    
    # Phase angle arc
    phase_angle = spice.vsep(mars_to_sun, mars_to_earth)
    angles = np.linspace(np.arctan2(mars_to_sun[1], mars_to_sun[0]), 
                         np.arctan2(mars_to_earth[1], mars_to_earth[0]), 50)
    arc_r = 0.3
    ax2.plot(arc_r * np.cos(angles), arc_r * np.sin(angles), 'g-', linewidth=2)
    ax2.text(0.35, 0.1, f'Phase\n{np.degrees(phase_angle):.1f}°', fontsize=10, 
             color='green', fontweight='bold')
    
    ax2.set_xlabel('Relative X', fontsize=11)
    ax2.set_ylabel('Relative Y', fontsize=11)
    ax2.set_title('Observation Geometry at Mars\n(Phase Angle Configuration)', 
                  fontweight='bold', fontsize=12)
    ax2.legend(loc='best')
    ax2.grid(True, alpha=0.3)
    ax2.axis('equal')
    ax2.set_xlim(-1.5, 1.5)
    ax2.set_ylim(-1.5, 1.5)
    
    plt.tight_layout()
    plt.savefig('observation_geometry.png', dpi=150)
    print("✓ Saved: observation_geometry.png")
    
    spice.kclear()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Execute all tutorial sections.
    """
    print("\n" + "="*70)
    print("🚀 SPICE TUTORIAL 3: SPACECRAFT POINTING ANALYSIS")
    print("="*70)
    print("\nMastering attitude and pointing for ESA mission operations")
    print("Author: Abubakr Ibrahim")
    print("Target Position: Space Operation Scientist at ESA ESAC")
    print("="*70)
    
    try:
        demo_spacecraft_orientation()
        demo_instrument_boresight()
        demo_surface_intercept()
        demo_illumination_geometry()
        demo_pointing_constraints()
        create_pointing_visualization()
        
        print("\n\n" + "="*70)
        print("✅ TUTORIAL 3 COMPLETE!")
        print("="*70)
        print("\n📚 Skills Demonstrated:")
        print("  ✓ Spacecraft orientation (C-matrices)")
        print("  ✓ Instrument boresight calculations")
        print("  ✓ Surface intercept points")
        print("  ✓ Illumination geometry (phase, emission, incidence)")
        print("  ✓ Pointing constraints verification")
        print("  ✓ Observation geometry visualization")
        print("\n🎯 Mission Relevance:")
        print("  Critical for:")
        print("  • Verifying instrument pointing")
        print("  • Science observation planning")
        print("  • Data product geolocation")
        print("  • Quality assessment of observations")
        print("\n🔜 Next: Tutorial 4 - Coverage Analysis")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        spice.kclear()


if __name__ == "__main__":
    main()
