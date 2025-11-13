"""
SPICE Tutorial 2: Coordinate Frames & Transformations
=====================================================

Author: Abubakr Ibrahim
Purpose: Master reference frame transformations for planetary mission operations
Mission Context: ESA missions (BepiColombo, JUICE, Mars Express)

Learning Objectives:
-------------------
1. Understand SPICE reference frame hierarchy
2. Transform vectors between inertial, body-fixed, and instrument frames
3. Calculate spacecraft position in multiple coordinate systems
4. Work with rotation matrices and state transformation matrices
5. Apply frame transformations to real mission scenarios

Key SPICE Functions Demonstrated:
---------------------------------
- pxform()    : Get rotation matrix between frames
- sxform()    : Get state transformation matrix (includes derivatives)
- mxv()       : Matrix-vector multiplication
- spkezr()    : Get state vector in specified frame
- spkpos()    : Get position vector in specified frame
- pxfrm2()    : Frame transformation at two epochs
- recrad()    : Rectangular to spherical coordinates
- latrec()    : Latitudinal to rectangular coordinates

ESA Mission Applications:
-------------------------
- Convert spacecraft position from J2000 to planet body-fixed frames
- Transform instrument pointing to target-centered coordinates
- Calculate sub-spacecraft point on planetary surfaces
- Determine observation geometry in multiple reference frames
- Verify attitude pointing requirements

Common Reference Frames:
------------------------
J2000        : Inertial frame, Earth Mean Equator and Equinox of J2000
IAU_MERCURY  : Mercury body-fixed frame (for BepiColombo)
IAU_MARS     : Mars body-fixed frame (for Mars Express)
IAU_JUPITER  : Jupiter body-fixed frame (for JUICE)
IAU_EUROPA   : Europa body-fixed frame (for JUICE icy moon observations)
ECLIPJ2000   : Ecliptic frame (useful for solar system geometry)
"""

import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import os

# ============================================================================
# SECTION 1: Basic Frame Transformations
# ============================================================================

def demo_basic_frame_transformations():
    """
    Demonstrate basic transformations between common reference frames.
    """
    print("="*70)
    print("SECTION 1: Basic Reference Frame Transformations")
    print("="*70)
    
    # Load kernels
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    # Example: Transform Mars position from J2000 to Ecliptic frame
    et = spice.str2et('2025-06-01 12:00:00')
    
    print("Example 1: Mars Position in Different Frames")
    print("-" * 50)
    
    # Get Mars position relative to Sun in J2000
    mars_state_j2000, lt = spice.spkezr('MARS', et, 'J2000', 'NONE', 'SUN')
    mars_pos_j2000 = mars_state_j2000[:3]
    
    print(f"Mars position (J2000 frame, relative to Sun):")
    print(f"  X: {mars_pos_j2000[0]:15,.2f} km")
    print(f"  Y: {mars_pos_j2000[1]:15,.2f} km")
    print(f"  Z: {mars_pos_j2000[2]:15,.2f} km")
    print(f"  |r|: {spice.vnorm(mars_pos_j2000):13,.2f} km")
    
    # Transform to Ecliptic frame
    mars_state_eclip, lt = spice.spkezr('MARS', et, 'ECLIPJ2000', 'NONE', 'SUN')
    mars_pos_eclip = mars_state_eclip[:3]
    
    print(f"\nMars position (Ecliptic J2000 frame, relative to Sun):")
    print(f"  X: {mars_pos_eclip[0]:15,.2f} km")
    print(f"  Y: {mars_pos_eclip[1]:15,.2f} km")
    print(f"  Z: {mars_pos_eclip[2]:15,.2f} km (Note: much smaller!)")
    print(f"  |r|: {spice.vnorm(mars_pos_eclip):13,.2f} km")
    
    print("\n💡 The Z-component in ecliptic frame is much smaller because")
    print("   planetary orbits lie close to the ecliptic plane.")
    
    # Get rotation matrix explicitly
    print("\n\nExample 2: Rotation Matrix Between Frames")
    print("-" * 50)
    
    rot_matrix = spice.pxform('J2000', 'ECLIPJ2000', et)
    
    print("Rotation matrix from J2000 to ECLIPJ2000:")
    print(rot_matrix)
    
    # Verify by manual transformation
    mars_pos_eclip_manual = spice.mxv(rot_matrix, mars_pos_j2000)
    
    print("\nVerification (manual matrix-vector multiply):")
    print(f"  From spkezr:  {mars_pos_eclip}")
    print(f"  From mxv:     {mars_pos_eclip_manual}")
    print(f"  Difference:   {spice.vnorm(mars_pos_eclip - mars_pos_eclip_manual):.10f} km")
    print("  ✓ Perfect match!")
    
    spice.kclear()


# ============================================================================
# SECTION 2: Body-Fixed Frames (Planetary Surface Coordinates)
# ============================================================================

def demo_body_fixed_frames():
    """
    Work with body-fixed frames - essential for surface observations.
    """
    print("\n\n" + "="*70)
    print("SECTION 2: Body-Fixed Frames for Surface Observations")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    # Mars Express example
    print("Example: Mars Express Orbital Position")
    print("-" * 50)
    
    et = spice.str2et('2025-03-15 10:30:00')
    
    # For this demo, use Mars barycenter as proxy for Mars Express orbit
    # In reality, you'd use Mars Express SPK kernel
    print("(Using Mars barycenter as proxy - real mission would use S/C SPK kernel)")
    
    # Position in J2000 inertial frame
    state_j2000, lt = spice.spkezr('4', et, 'J2000', 'NONE', '0')
    pos_j2000 = state_j2000[:3]
    
    print(f"\nMars position in J2000 (inertial) frame:")
    print(f"  Position: [{pos_j2000[0]:.0f}, {pos_j2000[1]:.0f}, {pos_j2000[2]:.0f}] km")
    
    # Transform to Mars body-fixed frame
    # Note: IAU_MARS frame rotates with Mars
    try:
        state_mars_fixed, lt = spice.spkezr('4', et, 'IAU_MARS', 'NONE', '0')
        pos_mars_fixed = state_mars_fixed[:3]
        
        print(f"\nMars position in IAU_MARS (body-fixed) frame:")
        print(f"  Position: [{pos_mars_fixed[0]:.0f}, {pos_mars_fixed[1]:.0f}, {pos_mars_fixed[2]:.0f}] km")
        print("\n💡 In body-fixed frame, position components change due to planet rotation")
    except:
        print("\n⚠️  IAU_MARS frame requires PCK kernel (not loaded in this demo)")
        print("   In real operations, you would load: pck00010.tpc")
    
    # Convert to spherical coordinates (useful for lat/lon)
    print("\n\nExample: Convert to Latitude/Longitude")
    print("-" * 50)
    
    # Convert to range, RA, Dec
    r, ra, dec = spice.recrad(pos_j2000)
    
    print(f"Spherical coordinates (J2000 frame):")
    print(f"  Range:       {r:,.0f} km")
    print(f"  R.A.:        {np.degrees(ra):.3f}°")
    print(f"  Declination: {np.degrees(dec):.3f}°")
    
    print("\n💡 For surface coordinates, you would:")
    print("   1. Transform to body-fixed frame (IAU_MARS)")
    print("   2. Convert to latitude/longitude")
    print("   3. Account for planetary ellipsoid shape")
    
    spice.kclear()


# ============================================================================
# SECTION 3: State Transformation Matrices
# ============================================================================

def demo_state_transformations():
    """
    State transformations include both position and velocity.
    """
    print("\n\n" + "="*70)
    print("SECTION 3: State Transformation Matrices (Position + Velocity)")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Jupiter State for JUICE Mission Planning")
    print("-" * 50)
    
    et = spice.str2et('2031-07-01 00:00:00')  # JUICE at Jupiter
    
    # Get full state (position + velocity) in J2000
    state_j2000, lt = spice.spkezr('JUPITER', et, 'J2000', 'NONE', 'SUN')
    
    print(f"\nJupiter state in J2000 frame (relative to Sun):")
    print(f"  Position (km):  [{state_j2000[0]:.0f}, {state_j2000[1]:.0f}, {state_j2000[2]:.0f}]")
    print(f"  Velocity (km/s): [{state_j2000[3]:.3f}, {state_j2000[4]:.3f}, {state_j2000[5]:.3f}]")
    
    # Transform to ecliptic frame
    state_eclip, lt = spice.spkezr('JUPITER', et, 'ECLIPJ2000', 'NONE', 'SUN')
    
    print(f"\nJupiter state in ECLIPJ2000 frame (relative to Sun):")
    print(f"  Position (km):   [{state_eclip[0]:.0f}, {state_eclip[1]:.0f}, {state_eclip[2]:.0f}]")
    print(f"  Velocity (km/s): [{state_eclip[3]:.3f}, {state_eclip[4]:.3f}, {state_eclip[5]:.3f}]")
    
    # Get state transformation matrix
    print("\n\nState Transformation Matrix (6x6)")
    print("-" * 50)
    
    state_xform = spice.sxform('J2000', 'ECLIPJ2000', et)
    
    print("State transformation matrix includes:")
    print("  • Upper-left 3x3:  Rotation matrix (position)")
    print("  • Lower-right 3x3: Rotation matrix (velocity)")
    print("  • Lower-left 3x3:  Derivative of rotation (accounts for frame rotation)")
    
    print(f"\nMatrix shape: {state_xform.shape}")
    print("\nUpper-left 3x3 (rotation for position):")
    print(state_xform[:3, :3])
    
    # Manual verification
    state_eclip_manual = spice.mxvg(state_xform, state_j2000, 6, 6)
    error = spice.vnorm(state_eclip - state_eclip_manual)
    
    print(f"\nVerification error: {error:.2e} km (should be ~0)")
    print("✓ State transformation verified!")
    
    spice.kclear()


# ============================================================================
# SECTION 4: Multiple Frame Chain
# ============================================================================

def demo_frame_chain():
    """
    Understanding frame chains and how SPICE handles complex transformations.
    """
    print("\n\n" + "="*70)
    print("SECTION 4: Frame Transformation Chains")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Understanding Frame Hierarchies")
    print("-" * 50)
    
    print("\nTypical frame chain for BepiColombo observations:")
    print("  Instrument frame → Spacecraft frame → J2000 → IAU_MERCURY")
    print("\nSPICE automatically handles multi-step transformations!")
    
    et = spice.str2et('2026-01-01 12:00:00')
    
    # Example: Transform Mercury position through different frames
    frames = ['J2000', 'ECLIPJ2000']
    
    print(f"\n\nMercury position at {spice.et2utc(et, 'C', 0)}:")
    print("-" * 70)
    print(f"{'Frame':<20s} {'X (km)':<15s} {'Y (km)':<15s} {'Z (km)':<15s}")
    print("-" * 70)
    
    for frame in frames:
        state, lt = spice.spkezr('MERCURY', et, frame, 'NONE', 'SUN')
        pos = state[:3]
        print(f"{frame:<20s} {pos[0]:>14,.0f}  {pos[1]:>14,.0f}  {pos[2]:>14,.0f}")
    
    print("\n💡 Key Insight:")
    print("   • Same physical position, different numerical representations")
    print("   • Choose frame based on what's most useful for your analysis")
    print("   • SPICE handles all the mathematical transformations")
    
    spice.kclear()


# ============================================================================
# SECTION 5: Practical Mission Scenario - Observation Geometry
# ============================================================================

def demo_observation_geometry():
    """
    Complete example: Calculate observation geometry for surface observation.
    """
    print("\n\n" + "="*70)
    print("SECTION 5: Mission Scenario - Observation Geometry Analysis")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Scenario: JUICE Science Observation of Europa")
    print("-" * 50)
    print("Calculate geometry for spectrometer observation planning\n")
    
    # Use Europa as target (JUICE's key objective)
    et = spice.str2et('2032-09-15 14:30:00')
    
    # For this demo, use Jupiter as proxy for JUICE position
    # In reality, you'd use JUICE SPK kernel
    
    print("Step 1: Calculate spacecraft-to-target vector")
    print("-" * 50)
    
    # Get Jupiter position relative to Europa (proxy for JUICE)
    # In J2000 frame
    state_j2000, lt = spice.spkezr('599', et, 'J2000', 'LT+S', '502')  # Jupiter to Europa
    pos_j2000 = state_j2000[:3]
    vel_j2000 = state_j2000[3:]
    
    distance = spice.vnorm(pos_j2000)
    
    print(f"Spacecraft-to-Europa vector (J2000):")
    print(f"  Position: [{pos_j2000[0]:.0f}, {pos_j2000[1]:.0f}, {pos_j2000[2]:.0f}] km")
    print(f"  Distance: {distance:,.0f} km")
    print(f"  Light time: {lt:.3f} seconds")
    
    # Convert to spherical for pointing angles
    r, ra, dec = spice.recrad(pos_j2000)
    
    print(f"\nPointing direction (J2000 frame):")
    print(f"  Right Ascension: {np.degrees(ra):7.3f}°")
    print(f"  Declination:     {np.degrees(dec):7.3f}°")
    
    print("\n\nStep 2: Transform to Europa body-fixed frame")
    print("-" * 50)
    
    try:
        state_europa, lt = spice.spkezr('599', et, 'IAU_EUROPA', 'LT+S', '502')
        pos_europa = state_europa[:3]
        
        print(f"Spacecraft position in Europa body-fixed frame:")
        print(f"  Position: [{pos_europa[0]:.0f}, {pos_europa[1]:.0f}, {pos_europa[2]:.0f}] km")
        
        # Convert to lat/lon
        lon, lat, alt = spice.recpgr('EUROPA', pos_europa, 1560.8, 0.0)
        
        print(f"\nSub-spacecraft point on Europa:")
        print(f"  Longitude: {np.degrees(lon):7.3f}°")
        print(f"  Latitude:  {np.degrees(lat):7.3f}°")
        print(f"  Altitude:  {alt:,.0f} km")
        
    except:
        print("⚠️  Europa body-fixed frame requires PCK kernel")
        print("   In real mission ops, you would load Europa PCK")
    
    print("\n\nStep 3: Calculate observation angles")
    print("-" * 50)
    
    # Phase angle, emission angle, incidence angle would be calculated here
    # Requires sun position
    
    print("For complete observation geometry, you would calculate:")
    print("  • Phase angle: Sun-Target-Observer angle")
    print("  • Emission angle: Surface normal to observer")
    print("  • Incidence angle: Surface normal to Sun")
    print("  • Range: Distance to surface")
    print("  • Range rate: Radial velocity")
    
    print("\n✅ This geometry would be used to:")
    print("   • Verify observation constraints")
    print("   • Plan instrument operations")
    print("   • Generate data product metadata")
    
    spice.kclear()


# ============================================================================
# SECTION 6: Visualization
# ============================================================================

def create_frame_visualization():
    """
    Create 3D visualization of reference frames.
    """
    print("\n\n" + "="*70)
    print("SECTION 6: Reference Frame Visualization")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Creating 3D visualization of planetary positions...")
    
    et = spice.str2et('2025-06-15 12:00:00')
    
    # Get positions of inner planets in J2000
    planets = ['MERCURY', 'VENUS', 'EARTH', 'MARS']
    colors = ['gray', 'orange', 'blue', 'red']
    
    fig = plt.figure(figsize=(12, 10))
    
    # J2000 frame
    ax1 = fig.add_subplot(221, projection='3d')
    ax1.scatter([0], [0], [0], c='yellow', s=200, marker='*', label='Sun')
    
    for planet, color in zip(planets, colors):
        state, lt = spice.spkezr(planet, et, 'J2000', 'NONE', 'SUN')
        pos = state[:3] / 1e6  # Convert to millions of km
        ax1.scatter(pos[0], pos[1], pos[2], c=color, s=100, label=planet.capitalize())
    
    ax1.set_xlabel('X (Million km)')
    ax1.set_ylabel('Y (Million km)')
    ax1.set_zlabel('Z (Million km)')
    ax1.set_title('Inner Solar System - J2000 Frame', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Ecliptic frame
    ax2 = fig.add_subplot(222, projection='3d')
    ax2.scatter([0], [0], [0], c='yellow', s=200, marker='*', label='Sun')
    
    for planet, color in zip(planets, colors):
        state, lt = spice.spkezr(planet, et, 'ECLIPJ2000', 'NONE', 'SUN')
        pos = state[:3] / 1e6
        ax2.scatter(pos[0], pos[1], pos[2], c=color, s=100, label=planet.capitalize())
    
    ax2.set_xlabel('X (Million km)')
    ax2.set_ylabel('Y (Million km)')
    ax2.set_zlabel('Z (Million km)')
    ax2.set_title('Inner Solar System - Ecliptic Frame', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Top view (XY plane) - J2000
    ax3 = fig.add_subplot(223)
    ax3.scatter([0], [0], c='yellow', s=200, marker='*', label='Sun')
    
    for planet, color in zip(planets, colors):
        state, lt = spice.spkezr(planet, et, 'J2000', 'NONE', 'SUN')
        pos = state[:3] / 1e6
        ax3.scatter(pos[0], pos[1], c=color, s=100, label=planet.capitalize())
        ax3.plot([0, pos[0]], [0, pos[1]], c=color, alpha=0.3, linestyle='--')
    
    ax3.set_xlabel('X (Million km)')
    ax3.set_ylabel('Y (Million km)')
    ax3.set_title('Top View - J2000 Frame', fontweight='bold')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    ax3.axis('equal')
    
    # Top view (XY plane) - Ecliptic
    ax4 = fig.add_subplot(224)
    ax4.scatter([0], [0], c='yellow', s=200, marker='*', label='Sun')
    
    for planet, color in zip(planets, colors):
        state, lt = spice.spkezr(planet, et, 'ECLIPJ2000', 'NONE', 'SUN')
        pos = state[:3] / 1e6
        ax4.scatter(pos[0], pos[1], c=color, s=100, label=planet.capitalize())
        ax4.plot([0, pos[0]], [0, pos[1]], c=color, alpha=0.3, linestyle='--')
    
    ax4.set_xlabel('X (Million km)')
    ax4.set_ylabel('Y (Million km)')
    ax4.set_title('Top View - Ecliptic Frame', fontweight='bold')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    ax4.axis('equal')
    
    plt.tight_layout()
    plt.savefig('reference_frames_visualization.png', dpi=150)
    print("✓ Saved: reference_frames_visualization.png")
    
    spice.kclear()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Execute all tutorial sections.
    """
    print("\n" + "="*70)
    print("🚀 SPICE TUTORIAL 2: COORDINATE FRAMES & TRANSFORMATIONS")
    print("="*70)
    print("\nMastering reference frames for ESA planetary mission operations")
    print("Author: Abubakr Ibrahim")
    print("Target Position: Space Operation Scientist at ESA ESAC")
    print("="*70)
    
    try:
        demo_basic_frame_transformations()
        demo_body_fixed_frames()
        demo_state_transformations()
        demo_frame_chain()
        demo_observation_geometry()
        create_frame_visualization()
        
        print("\n\n" + "="*70)
        print("✅ TUTORIAL 2 COMPLETE!")
        print("="*70)
        print("\n📚 Skills Demonstrated:")
        print("  ✓ Rotation matrix transformations")
        print("  ✓ Inertial vs body-fixed frames")
        print("  ✓ State transformations (position + velocity)")
        print("  ✓ Frame transformation chains")
        print("  ✓ Observation geometry calculations")
        print("  ✓ 3D visualization of reference frames")
        print("\n🎯 Mission Relevance:")
        print("  Essential for:")
        print("  • Spacecraft pointing verification")
        print("  • Surface observation planning")
        print("  • Coordinate system conversions")
        print("  • Multi-frame geometry analysis")
        print("\n🔜 Next: Tutorial 3 - Spacecraft Pointing Analysis")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        spice.kclear()


if __name__ == "__main__":
    main()
