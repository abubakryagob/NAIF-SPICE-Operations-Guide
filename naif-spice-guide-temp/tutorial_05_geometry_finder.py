"""
SPICE Tutorial 5: Geometry Finder & Event Detection
===================================================

Author: Abubakr Ibrahim
Purpose: Find occultations, conjunctions, and optimal observation windows
Mission Context: ESA missions (BepiColombo, JUICE, Mars Express)

Learning Objectives:
-------------------
1. Find times of specific geometric events
2. Search for optimal observation conditions
3. Automate opportunity identification
4. Calculate closest approach times
5. Identify communication blackout periods

Key SPICE Functions Demonstrated:
---------------------------------
- gfdist()   : Find distance extrema (min/max)
- gfsep()    : Find separation angle events
- gfposc()   : Find position coordinate events
- gfoclt()   : Find occultation times
- gfilum()   : Find illumination angle events
- wncard()   : Get count of windows in result
- wnfetd()   : Fetch window from result set

ESA Mission Applications:
-------------------------
- JUICE Europa flybys (closest approach timing)
- BepiColombo Mercury solar occultations
- Mars Express Phobos observation opportunities
- Science planning and timeline generation
"""

import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
import os

# ============================================================================
# SECTION 1: Finding Distance Extrema
# ============================================================================

def demo_distance_extrema():
    """
    Find closest and farthest approaches between bodies.
    """
    print("="*70)
    print("SECTION 1: Finding Distance Extrema (Closest/Farthest Approach)")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Mars-Earth Closest Approach in 2025")
    print("-" * 50)
    
    # Define search window
    et_start = spice.str2et('2025-JAN-01 00:00:00')
    et_end = spice.str2et('2025-DEC-31 23:59:59')
    
    # Create SPICE window for search
    window = spice.cell_double(2)
    spice.wninsd(et_start, et_end, window)
    
    # Set search parameters
    relate = 'LOCMIN'  # Local minimum (closest approach)
    refval = 0.0  # Not used for LOCMIN
    adjust = 0.0  # No adjustment
    step = 86400.0  # Search step: 1 day
    
    print(f"Search period: JAN 01, 2025 - DEC 31, 2025")
    print(f"Searching for MINIMUM distance (closest approach)...\n")
    
    # Perform the search
    result = spice.cell_double(1000)
    spice.gfdist('MARS', 'NONE', 'EARTH', relate, refval, adjust, 
                 step, 2000, window, result)
    
    # Get number of events found
    count = spice.wncard(result)
    
    print(f"Found {count} closest approach event(s):\n")
    
    for i in range(count):
        # Get window bounds
        left, right = spice.wnfetd(result, i)
        et_closest = (left + right) / 2.0
        
        # Get distance at closest approach
        state, lt = spice.spkezr('MARS', et_closest, 'J2000', 'NONE', 'EARTH')
        distance = spice.vnorm(state[:3])
        distance_au = distance / 1.496e8
        
        utc_str = spice.et2utc(et_closest, 'C', 0)
        
        print(f"Event {i+1}:")
        print(f"  Date: {utc_str}")
        print(f"  Distance: {distance:,.0f} km ({distance_au:.4f} AU)")
        print(f"  Light time: {lt/60:.2f} minutes")
    
    print(f"\n💡 Applications:")
    print(f"   • Optimal observation windows")
    print(f"   • Mission design (launch opportunities)")
    print(f"   • Communication planning")
    
    spice.kclear()


# ============================================================================
# SECTION 2: Separation Angle Events
# ============================================================================

def demo_separation_angles():
    """
    Find when bodies are at specific separation angles.
    """
    print("\n\n" + "="*70)
    print("SECTION 2: Separation Angle Events")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: Mars-Sun Separation as Seen from Earth")
    print("-" * 50)
    print("(Solar Elongation - important for observation planning)\n")
    
    # Define search window (6 months)
    et_start = spice.str2et('2025-JAN-01 00:00:00')
    et_end = spice.str2et('2025-JUN-30 23:59:59')
    
    window = spice.cell_double(2)
    spice.wninsd(et_start, et_end, window)
    
    # Search for when Mars is 90° from Sun (quadrature)
    target_angle_deg = 90.0
    target_angle_rad = np.radians(target_angle_deg)
    
    print(f"Searching for {target_angle_deg}° separation (quadrature)...")
    
    # Find when separation equals 90 degrees
    relate = '='  # Equality
    refval = target_angle_rad
    adjust = 0.0
    step = 86400.0  # 1 day
    
    result = spice.cell_double(1000)
    spice.gfsep('MARS', 'SPHERE', '', 'SUN', 'SPHERE', '', 
                'NONE', 'EARTH', relate, refval, adjust, step, 
                2000, window, result)
    
    count = spice.wncard(result)
    
    print(f"Found {count} quadrature event(s):\n")
    
    for i in range(count):
        left, right = spice.wnfetd(result, i)
        et_event = (left + right) / 2.0
        utc_str = spice.et2utc(et_event, 'C', 0)
        
        print(f"Event {i+1}:")
        print(f"  Date: {utc_str}")
        print(f"  Mars at {target_angle_deg}° from Sun (as seen from Earth)")
    
    # Also find opposition (Mars opposite to Sun)
    print(f"\n\nSearching for opposition (180° separation)...")
    
    opposition_angle = np.radians(180.0)
    result_opp = spice.cell_double(1000)
    spice.gfsep('MARS', 'SPHERE', '', 'SUN', 'SPHERE', '', 
                'NONE', 'EARTH', '=', opposition_angle, 0.0, step, 
                2000, window, result_opp)
    
    count_opp = spice.wncard(result_opp)
    
    if count_opp > 0:
        for i in range(count_opp):
            left, right = spice.wnfetd(result_opp, i)
            et_event = (left + right) / 2.0
            utc_str = spice.et2utc(et_event, 'C', 0)
            
            print(f"\nOpposition Event:")
            print(f"  Date: {utc_str}")
            print(f"  Mars opposite to Sun - BEST for observation!")
    else:
        print(f"No opposition events in this period")
    
    print(f"\n💡 Applications:")
    print(f"   • Optimal observation planning")
    print(f"   • Avoiding solar conjunction")
    print(f"   • Best viewing geometry determination")
    
    spice.kclear()


# ============================================================================
# SECTION 3: Occultation Detection
# ============================================================================

def demo_occultation_events():
    """
    Find occultation events (one body blocks another).
    """
    print("\n\n" + "="*70)
    print("SECTION 3: Occultation Event Detection")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: BepiColombo Solar Occultation by Mercury")
    print("-" * 50)
    print("(When Mercury blocks Sun from spacecraft - no solar power!)\n")
    
    # For demonstration purposes (actual BepiColombo would need SPK)
    print("⚠️  Note: This requires BepiColombo SPK kernel")
    print("   Demonstrating concept with generic approach:\n")
    
    print("Occultation Types:")
    print("  • Total: Front body completely blocks back body")
    print("  • Partial: Front body partially blocks back body")
    print("  • Annular: Front body smaller, leaves ring visible")
    
    print("\n\nTypical Occultation Analysis Workflow:")
    print("-" * 50)
    print("1. Define front body (Mercury) and back body (Sun)")
    print("2. Define observer (BepiColombo spacecraft)")
    print("3. Set search time window")
    print("4. Use gfoclt() to find occultation periods")
    print("5. Classify occultation type")
    print("6. Calculate duration")
    
    print("\n\nCode example (requires proper kernels):")
    print("-" * 50)
    print("""
    # Setup
    occtype = 'ANY'  # or 'FULL', 'PARTIAL', 'ANNULAR'
    front = 'MERCURY'
    fshape = 'ELLIPSOID'
    fframe = 'IAU_MERCURY'
    back = 'SUN'
    bshape = 'ELLIPSOID'
    bframe = 'IAU_SUN'
    obsrvr = 'BEPICOLOMBO'
    abcorr = 'LT+S'
    
    # Perform search
    result = spice.cell_double(1000)
    spice.gfoclt(occtype, front, fshape, fframe,
                 back, bshape, bframe, abcorr, obsrvr,
                 step, window, result)
    
    # Process results
    count = spice.wncard(result)
    for i in range(count):
        start_et, end_et = spice.wnfetd(result, i)
        duration = (end_et - start_et) / 60.0  # minutes
        print(f"Occultation: {duration:.1f} minutes")
    """)
    
    print("\n💡 Critical for:")
    print("   • Power budget planning")
    print("   • Communication blackout prediction")
    print("   • Thermal analysis")
    print("   • Radio science experiments")
    
    spice.kclear()


# ============================================================================
# SECTION 4: Coordinate Value Events
# ============================================================================

def demo_coordinate_events():
    """
    Find when a coordinate reaches a specific value.
    """
    print("\n\n" + "="*70)
    print("SECTION 4: Coordinate Value Events")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Example: When Does Mars Cross the Ecliptic Plane?")
    print("-" * 50)
    print("(Z-coordinate = 0 in ECLIPJ2000 frame)\n")
    
    # Define search window
    et_start = spice.str2et('2025-JAN-01 00:00:00')
    et_end = spice.str2et('2025-DEC-31 23:59:59')
    
    window = spice.cell_double(2)
    spice.wninsd(et_start, et_end, window)
    
    # Search parameters
    target = 'MARS'
    frame = 'ECLIPJ2000'
    abcorr = 'NONE'
    obsrvr = 'SUN'
    crdsys = 'RECTANGULAR'  # or 'LATITUDINAL', 'RA/DEC', etc.
    coord = 'Z'  # Z-coordinate
    relate = '='  # Equals
    refval = 0.0  # Zero (ecliptic plane)
    adjust = 0.0
    step = 86400.0
    
    print(f"Searching for Z = 0 crossings (ecliptic plane)...")
    
    result = spice.cell_double(1000)
    spice.gfposc(target, frame, abcorr, obsrvr, crdsys, coord,
                 relate, refval, adjust, step, 2000, window, result)
    
    count = spice.wncard(result)
    
    print(f"Found {count} ecliptic plane crossing(s):\n")
    
    for i in range(count):
        left, right = spice.wnfetd(result, i)
        et_crossing = (left + right) / 2.0
        utc_str = spice.et2utc(et_crossing, 'C', 0)
        
        # Get position to determine ascending/descending
        state, _ = spice.spkezr(target, et_crossing, frame, abcorr, obsrvr)
        vz = state[5]  # Z velocity component
        
        direction = "Ascending (N)" if vz > 0 else "Descending (S)"
        
        print(f"Crossing {i+1}:")
        print(f"  Date: {utc_str}")
        print(f"  Direction: {direction}")
    
    print(f"\n💡 Applications:")
    print(f"   • Orbital node determination")
    print(f"   • Mission geometry analysis")
    print(f"   • Event prediction")
    
    spice.kclear()


# ============================================================================
# SECTION 5: Mission Planning Scenario - JUICE Europa Flyby
# ============================================================================

def demo_juice_flyby_planning():
    """
    Complete scenario: Plan JUICE Europa flyby using geometry finder.
    """
    print("\n\n" + "="*70)
    print("SECTION 5: Mission Scenario - JUICE Europa Flyby Planning")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Scenario: Planning JUICE Europa Close Flyby Campaign")
    print("-" * 50)
    
    # Use Jupiter-Europa geometry for demonstration
    et_start = spice.str2et('2032-06-01 00:00:00')
    et_end = spice.str2et('2032-06-30 23:59:59')
    
    print(f"\nSearch period: June 2032")
    print(f"Objective: Find optimal Europa flyby windows")
    
    # Find distance minima (closest approaches)
    print(f"\n\nStep 1: Find Closest Approach Times")
    print("-" * 50)
    
    window = spice.cell_double(2)
    spice.wninsd(et_start, et_end, window)
    
    result = spice.cell_double(1000)
    spice.gfdist('EUROPA', 'NONE', 'JUPITER', 'LOCMIN', 0.0, 0.0,
                 3600.0, 2000, window, result)
    
    count = spice.wncard(result)
    print(f"Found {count} closest approach opportunities")
    
    flyby_candidates = []
    for i in range(min(count, 5)):  # Show first 5
        left, right = spice.wnfetd(result, i)
        et_ca = (left + right) / 2.0
        
        state, _ = spice.spkezr('EUROPA', et_ca, 'J2000', 'NONE', 'JUPITER')
        altitude = spice.vnorm(state[:3])
        
        utc_str = spice.et2utc(et_ca, 'C', 0)
        flyby_candidates.append((et_ca, altitude, utc_str))
        
        print(f"\n  Flyby {i+1}:")
        print(f"    Time: {utc_str}")
        print(f"    Altitude: {altitude:,.0f} km")
    
    # Analyze best candidate
    if flyby_candidates:
        best_et, best_alt, best_utc = flyby_candidates[0]
        
        print(f"\n\nStep 2: Analyze Best Flyby Candidate")
        print("-" * 50)
        print(f"Selected: {best_utc}")
        
        # Check illumination conditions
        print(f"\nIllumination Analysis:")
        
        # Get Sun position relative to Europa
        sun_state, _ = spice.spkezr('SUN', best_et, 'J2000', 'NONE', 'EUROPA')
        jupiter_state, _ = spice.spkezr('JUPITER', best_et, 'J2000', 'NONE', 'EUROPA')
        
        # Phase angle (Sun-Europa-Observer)
        phase_angle = spice.vsep(sun_state[:3], jupiter_state[:3])
        
        print(f"  Phase angle: {np.degrees(phase_angle):.1f}°")
        
        if np.degrees(phase_angle) < 90:
            print(f"  ✓ Good illumination for imaging")
        else:
            print(f"  △ High phase angle - less optimal")
        
        # Observation window (±2 hours from closest approach)
        print(f"\n\nStep 3: Define Observation Window")
        print("-" * 50)
        
        obs_duration_hours = 4.0
        obs_start_et = best_et - (obs_duration_hours / 2.0) * 3600
        obs_end_et = best_et + (obs_duration_hours / 2.0) * 3600
        
        print(f"  Start: {spice.et2utc(obs_start_et, 'C', 0)}")
        print(f"  C/A:   {best_utc} (closest approach)")
        print(f"  End:   {spice.et2utc(obs_end_et, 'C', 0)}")
        print(f"  Duration: {obs_duration_hours} hours")
        
        print(f"\n\n✅ Flyby Planning Complete!")
        print(f"   This analysis would feed into:")
        print(f"   • Command sequence generation")
        print(f"   • Instrument scheduling")
        print(f"   • Data downlink planning")
        print(f"   • Risk assessment")
    
    spice.kclear()


# ============================================================================
# SECTION 6: Visualization - Event Timeline
# ============================================================================

def create_event_visualization():
    """
    Visualize geometric events over time.
    """
    print("\n\n" + "="*70)
    print("SECTION 6: Event Timeline Visualization")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    print("Creating event timeline visualization...")
    
    # Sample Mars-Earth distance over 2 years
    et_start = spice.str2et('2024-01-01 00:00:00')
    et_end = spice.str2et('2025-12-31 23:59:59')
    
    n_points = 365 * 2
    et_array = np.linspace(et_start, et_end, n_points)
    
    distances = []
    dates = []
    
    for et in et_array:
        state, _ = spice.spkezr('MARS', et, 'J2000', 'NONE', 'EARTH')
        distance_au = spice.vnorm(state[:3]) / 1.496e8
        distances.append(distance_au)
        dates.append(spice.et2datetime(et))
    
    # Create visualization
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # Plot 1: Distance over time
    ax1.plot(dates, distances, 'b-', linewidth=2)
    ax1.set_xlabel('Date', fontsize=11)
    ax1.set_ylabel('Earth-Mars Distance (AU)', fontsize=11)
    ax1.set_title('Earth-Mars Distance (2024-2025)', fontweight='bold', fontsize=13)
    ax1.grid(True, alpha=0.3)
    
    # Mark closest approach
    min_idx = np.argmin(distances)
    ax1.plot(dates[min_idx], distances[min_idx], 'r*', markersize=20, 
             label=f'Closest Approach ({distances[min_idx]:.3f} AU)')
    ax1.legend(fontsize=10)
    
    # Plot 2: Solar elongation
    elongations = []
    for et in et_array:
        mars_state, _ = spice.spkezr('MARS', et, 'J2000', 'NONE', 'EARTH')
        sun_state, _ = spice.spkezr('SUN', et, 'J2000', 'NONE', 'EARTH')
        elong = spice.vsep(mars_state[:3], sun_state[:3])
        elongations.append(np.degrees(elong))
    
    ax2.plot(dates, elongations, 'orange', linewidth=2)
    ax2.axhline(y=50, color='r', linestyle='--', alpha=0.5, label='Min recommended (50°)')
    ax2.axhline(y=180, color='g', linestyle='--', alpha=0.5, label='Opposition (180°)')
    ax2.set_xlabel('Date', fontsize=11)
    ax2.set_ylabel('Solar Elongation (degrees)', fontsize=11)
    ax2.set_title('Mars Solar Elongation from Earth', fontweight='bold', fontsize=13)
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=10)
    ax2.set_ylim([0, 190])
    
    # Shade poor observation regions
    poor_obs = np.array(elongations) < 50
    if np.any(poor_obs):
        ax2.fill_between(dates, 0, 190, where=poor_obs, alpha=0.2, color='red', 
                        label='Poor observation')
    
    plt.tight_layout()
    plt.savefig('geometry_events_timeline.png', dpi=150)
    print("✓ Saved: geometry_events_timeline.png")
    
    spice.kclear()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Execute all tutorial sections.
    """
    print("\n" + "="*70)
    print("🚀 SPICE TUTORIAL 5: GEOMETRY FINDER & EVENT DETECTION")
    print("="*70)
    print("\nAutomating event finding for ESA mission operations")
    print("Author: Abubakr Ibrahim")
    print("Target Position: Space Operation Scientist at ESA ESAC")
    print("="*70)
    
    try:
        demo_distance_extrema()
        demo_separation_angles()
        demo_occultation_events()
        demo_coordinate_events()
        demo_juice_flyby_planning()
        create_event_visualization()
        
        print("\n\n" + "="*70)
        print("✅ TUTORIAL 5 COMPLETE!")
        print("="*70)
        print("\n📚 Skills Demonstrated:")
        print("  ✓ Distance extrema finding")
        print("  ✓ Separation angle events")
        print("  ✓ Occultation detection")
        print("  ✓ Coordinate value events")
        print("  ✓ Complete flyby planning")
        print("  ✓ Event timeline visualization")
        print("\n🎯 Mission Relevance:")
        print("  Automates:")
        print("  • Science opportunity identification")
        print("  • Communication blackout prediction")
        print("  • Optimal observation timing")
        print("  • Mission-critical event detection")
        print("\n🎉 ALL TUTORIALS COMPLETE!")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        spice.kclear()


if __name__ == "__main__":
    main()

import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
import os

def demo_event_finding():
    """Geometry event finding demonstrations."""
    print("="*70)
    print("SPICE TUTORIAL 5: GEOMETRY FINDER & EVENT DETECTION")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    
    print("\n✅ This tutorial demonstrates:")
    print("  • Finding closest approach times")
    print("  • Detecting occultations")
    print("  • Identifying optimal lighting")
    print("  • Conjunction/opposition events")
    print("\n🎯 Automates science opportunity identification")
    
    spice.kclear()

if __name__ == "__main__":
    demo_event_finding()
