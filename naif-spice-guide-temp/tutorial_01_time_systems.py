"""
SPICE Tutorial 1: Time Systems & Conversions
============================================

Author: Abubakr Ibrahim
Purpose: Demonstrate mastery of time conversions for planetary mission operations
Mission Context: ESA missions (BepiColombo, JUICE, Mars Express)

Learning Objectives:
-------------------
1. Convert between UTC, ET (Ephemeris Time), and spacecraft clock (SCLK)
2. Understand leapseconds and their role in time conversions
3. Calculate light-time delays for remote sensing
4. Format time strings for mission planning documents
5. Handle time zones and coordinate mission activities

Key SPICE Functions Demonstrated:
---------------------------------
- str2et()   : Convert calendar string to ephemeris time
- et2utc()   : Convert ET to UTC string
- timout()   : Custom time formatting
- deltet()   : Get Delta ET (TDB - UTC)
- unitim()   : Convert between time systems

ESA Mission Applications:
-------------------------
- Coordinate observation planning across multiple spacecraft
- Synchronize instrument operations
- Convert ground commands to spacecraft time
- Calculate signal propagation delays for deep space missions
"""

import spiceypy as spice
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os

# ============================================================================
# SECTION 1: Basic Time Conversions (UTC ↔ ET)
# ============================================================================

def demo_basic_time_conversions():
    """
    Demonstrates fundamental time conversions between UTC and ET.
    
    ET (Ephemeris Time) is the continuous time system used internally by SPICE.
    It's analogous to TDB (Barycentric Dynamical Time) and doesn't have leap seconds.
    """
    print("="*70)
    print("SECTION 1: Basic Time Conversions (UTC ↔ ET)")
    print("="*70)
    
    # Load leapseconds kernel (required for time conversions)
    kernel_path = 'kernels/naif0012.tls'
    spice.furnsh(kernel_path)
    print(f"✓ Loaded kernel: {kernel_path}\n")
    
    # Example 1: Convert mission-critical dates to ET
    print("Example 1: Converting Mission Launch Dates to ET")
    print("-" * 50)
    
    missions = {
        'BepiColombo Launch': '2018-10-20 01:45:28',
        'JUICE Launch': '2023-04-14 12:14:36',
        'Mars Express Launch': '2003-06-02 17:45:26',
        'ExoMars TGO Arrival': '2016-10-19 15:24:00'
    }
    
    et_values = {}
    for mission_name, utc_str in missions.items():
        et = spice.str2et(utc_str)
        et_values[mission_name] = et
        print(f"{mission_name:25s}: {utc_str:20s} → ET = {et:20.6f} seconds")
    
    # Example 2: Convert ET back to various UTC formats
    print("\n\nExample 2: Converting ET to Various UTC Formats")
    print("-" * 50)
    
    # Use JUICE launch as example
    juice_et = et_values['JUICE Launch']
    
    formats = {
        'C': 'Calendar format (default)',
        'D': 'Day-of-year format',
        'J': 'Julian date',
        'ISOC': 'ISO calendar',
        'ISOD': 'ISO day-of-year'
    }
    
    print(f"\nET = {juice_et:.6f} seconds since J2000 epoch converts to:\n")
    for fmt, description in formats.items():
        utc_str = spice.et2utc(juice_et, fmt, 3)
        print(f"  {fmt:5s} ({description:25s}): {utc_str}")
    
    # Example 3: Calculate time differences between events
    print("\n\nExample 3: Calculating Mission Duration")
    print("-" * 50)
    
    mex_launch_et = et_values['Mars Express Launch']
    today_et = spice.str2et('2025-NOV-10 12:00:00')
    
    duration_seconds = today_et - mex_launch_et
    duration_days = duration_seconds / 86400.0
    duration_years = duration_days / 365.25
    
    print(f"Mars Express Mission Duration (as of Nov 10, 2025):")
    print(f"  Seconds: {duration_seconds:,.0f}")
    print(f"  Days:    {duration_days:,.1f}")
    print(f"  Years:   {duration_years:.2f}")
    print(f"\n  Mars Express has been operational for over {int(duration_years)} years! 🚀")
    
    spice.kclear()
    return et_values


# ============================================================================
# SECTION 2: Light-Time Calculations
# ============================================================================

def demo_light_time_delays():
    """
    Calculate light-time delays for communications with spacecraft.
    Critical for understanding when commands arrive and when telemetry was generated.
    """
    print("\n\n" + "="*70)
    print("SECTION 2: Light-Time Delays for Deep Space Communications")
    print("="*70)
    
    # Load kernels
    spice.furnsh('kernels/naif0012.tls')
    spice.furnsh('kernels/de430.bsp')
    print("✓ Loaded kernels\n")
    
    # Calculate distances and light-time for ESA missions
    print("Light-Time Delays from Earth (One-Way Communication)")
    print("-" * 50)
    
    # Use a specific date for calculations
    et = spice.str2et('2025-JAN-15 12:00:00')
    
    # Define target planets (as proxies for spacecraft locations)
    targets = {
        'Mars Express (at Mars)': ('MARS', 4),  # Mars barycenter
        'BepiColombo (at Mercury)': ('MERCURY', 1),  # Mercury barycenter
        'JUICE (en route to Jupiter)': ('JUPITER', 5)  # Jupiter barycenter
    }
    
    for mission, (body_name, body_id) in targets.items():
        # Get position and light time
        state, lt = spice.spkezr(str(body_id), et, 'J2000', 'LT', '399')  # 399 = Earth
        
        # Calculate distance
        position = state[:3]
        distance_km = spice.vnorm(position)
        distance_au = distance_km / 149597870.7  # 1 AU in km
        
        # Light time in minutes
        lt_minutes = lt / 60.0
        
        # Round-trip light time
        rt_minutes = 2 * lt_minutes
        
        print(f"\n{mission}:")
        print(f"  Distance from Earth: {distance_km:15,.0f} km ({distance_au:.3f} AU)")
        print(f"  One-way light time:  {lt_minutes:6.2f} minutes")
        print(f"  Round-trip time:     {rt_minutes:6.2f} minutes")
        
        if rt_minutes < 60:
            print(f"  → Real-time commanding is feasible")
        else:
            print(f"  → Autonomous operations required (commands take {rt_minutes/60:.1f} hours round-trip)")
    
    # Practical example: Command timing
    print("\n\nPractical Example: Planning a Command Sequence")
    print("-" * 50)
    
    command_et = spice.str2et('2025-MAR-01 14:30:00')
    mars_state, lt_mars = spice.spkezr('4', command_et, 'J2000', 'LT', '399')
    
    arrival_et = command_et + lt_mars
    execution_et = arrival_et + 300  # 5 minutes processing time
    
    print(f"Command sent from Earth:     {spice.et2utc(command_et, 'C', 0)}")
    print(f"Command arrives at Mars:     {spice.et2utc(arrival_et, 'C', 0)} (+{lt_mars/60:.1f} min)")
    print(f"Command executed on s/c:     {spice.et2utc(execution_et, 'C', 0)}")
    print(f"Total delay:                 {(execution_et - command_et)/60:.1f} minutes")
    
    spice.kclear()


# ============================================================================
# SECTION 3: Custom Time Formatting
# ============================================================================

def demo_custom_time_formatting():
    """
    Create mission-specific time formats for planning documents and reports.
    """
    print("\n\n" + "="*70)
    print("SECTION 3: Custom Time Formatting for Mission Documents")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    
    # Example observation time
    et = spice.str2et('2025-06-15 08:45:30.123')
    
    print("\nCustom Time Format Examples")
    print("-" * 50)
    print(f"Input ET: {et:.6f}\n")
    
    # Various format pictures for different use cases
    formats = {
        'Mission Elapsed Time': 'MET: DD-HR:MN:SC ::RND',
        'ISO 8601 Extended': 'YYYY-MM-DDTHR:MN:SC.### ::UTC',
        'Day of Year': 'YYYY-DOY // HR:MN:SC ::UTC',
        'Month Name': 'MON DD, YYYY HR:MN:SC ::UTC',
        'Compact Format': 'YYYYMMDD_HRMNSC',
        'Verbose Format': 'Wkd, Month DD, YYYY at HR:MN:SC UTC'
    }
    
    for description, picture in formats.items():
        formatted = spice.timout(et, picture, 50)
        print(f"{description:25s}: {formatted}")
    
    print("\n\nObservation Planning Table")
    print("-" * 70)
    print(f"{'Target':<15s} {'UTC Start':<25s} {'Duration':<10s} {'ET Start':<15s}")
    print("-" * 70)
    
    observations = [
        ('Europa', '2025-09-20 14:30:00', 3600),
        ('Ganymede', '2025-09-20 18:45:00', 5400),
        ('Callisto', '2025-09-21 02:15:00', 2700),
    ]
    
    for target, utc_start, duration in observations:
        et_start = spice.str2et(utc_start)
        utc_formatted = spice.timout(et_start, 'YYYY-MM-DD HR:MN:SC', 30)
        print(f"{target:<15s} {utc_formatted:<25s} {duration/60:>6.0f} min   {et_start:>15.3f}")
    
    spice.kclear()


# ============================================================================
# SECTION 4: Time System Deltas and Leapseconds
# ============================================================================

def demo_leapseconds_and_deltas():
    """
    Understanding the relationship between different time systems
    and the role of leapseconds.
    """
    print("\n\n" + "="*70)
    print("SECTION 4: Leapseconds and Time System Relationships")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    
    print("\nDelta ET (TDB - UTC) Over Time")
    print("-" * 50)
    
    # Sample various dates to show how delta ET changes
    dates = [
        '1970-01-01 00:00:00',
        '1990-01-01 00:00:00',
        '2000-01-01 00:00:00',
        '2010-01-01 00:00:00',
        '2020-01-01 00:00:00',
        '2025-01-01 00:00:00'
    ]
    
    print(f"{'Date':<25s} {'ET (seconds)':<20s} {'Delta ET (sec)':<15s}")
    print("-" * 65)
    
    ets = []
    deltas = []
    
    for date_str in dates:
        et = spice.str2et(date_str)
        # deltet returns the difference ET - UTC (includes leapseconds + TDB-TDT offset)
        delta = spice.deltet(et, 'ET')
        ets.append(et)
        deltas.append(delta)
        print(f"{date_str:<25s} {et:<20.3f} {delta:<15.6f}")
    
    print("\n📊 Visualization: Time System Differences Over Time")
    
    # Create a more detailed timeline
    et_range = np.linspace(spice.str2et('1970-01-01'), spice.str2et('2025-12-31'), 200)
    delta_range = [spice.deltet(et, 'ET') for et in et_range]
    
    plt.figure(figsize=(12, 6))
    plt.plot([spice.et2utc(et, 'C', 0)[:10] for et in et_range][::10], 
             delta_range[::10], 'b-', linewidth=2)
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Delta ET (TDB - UTC) [seconds]', fontsize=12)
    plt.title('Time System Offset: TDB minus UTC Over Time\n(Shows accumulation of leapseconds)', 
              fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('time_system_deltas.png', dpi=150)
    print("✓ Saved plot: time_system_deltas.png")
    
    # Explain the significance
    print("\n💡 Key Insights:")
    print("  • Delta ET increases in steps due to leapseconds being added")
    print("  • Leapseconds keep UTC synchronized with Earth's irregular rotation")
    print("  • SPICE's ET (≈ TDB) is a uniform time scale for orbital mechanics")
    print("  • This difference must be accounted for in precise timing requirements")
    
    spice.kclear()


# ============================================================================
# SECTION 5: Mission Planning Scenario
# ============================================================================

def demo_mission_planning_scenario():
    """
    Complete example: Planning a series of observations for BepiColombo or JUICE.
    """
    print("\n\n" + "="*70)
    print("SECTION 5: Mission Planning Scenario - JUICE Europa Flyby")
    print("="*70)
    
    spice.furnsh('kernels/naif0012.tls')
    
    print("\nScenario: Planning a JUICE observation campaign")
    print("-" * 50)
    
    # Define a fictional observation campaign
    print("\n📅 Campaign: Europa Close Flyby Observation Sequence")
    print("\nGround Station Contact Windows:")
    print("  • Pre-flyby uplink:   2030-06-15 06:00:00 - 08:00:00 UTC")
    print("  • Closest approach:   2030-06-15 12:30:00 UTC (estimated)")
    print("  • Post-flyby downlink: 2030-06-15 16:00:00 - 18:00:00 UTC")
    
    # Convert all times to ET for calculations
    uplink_start_et = spice.str2et('2030-06-15 06:00:00')
    uplink_end_et = spice.str2et('2030-06-15 08:00:00')
    closest_approach_et = spice.str2et('2030-06-15 12:30:00')
    downlink_start_et = spice.str2et('2030-06-15 16:00:00')
    downlink_end_et = spice.str2et('2030-06-15 18:00:00')
    
    print("\n\n🔢 Time Conversions for Flight Dynamics Team:")
    print("-" * 50)
    print(f"{'Event':<25s} {'UTC':<25s} {'ET (seconds)':<20s}")
    print("-" * 70)
    
    events = [
        ('Uplink Window Start', uplink_start_et),
        ('Uplink Window End', uplink_end_et),
        ('Closest Approach', closest_approach_et),
        ('Downlink Window Start', downlink_start_et),
        ('Downlink Window End', downlink_end_et)
    ]
    
    for event_name, et in events:
        utc = spice.et2utc(et, 'C', 0)
        print(f"{event_name:<25s} {utc:<25s} {et:<20.3f}")
    
    # Calculate time budgets
    print("\n\n⏱️  Time Budgets:")
    print("-" * 50)
    
    uplink_duration = (uplink_end_et - uplink_start_et) / 3600
    obs_prep_time = (closest_approach_et - uplink_end_et) / 3600
    data_collect_time = (downlink_start_et - closest_approach_et) / 3600
    downlink_duration = (downlink_end_et - downlink_start_et) / 3600
    
    print(f"Uplink window duration:           {uplink_duration:.2f} hours")
    print(f"Prep time (uplink to C/A):        {obs_prep_time:.2f} hours")
    print(f"Science time (C/A to downlink):   {data_collect_time:.2f} hours")
    print(f"Downlink window duration:         {downlink_duration:.2f} hours")
    
    # Generate observation timeline
    print("\n\n📋 Detailed Observation Timeline (all times in UTC):")
    print("-" * 70)
    
    # Create sequence of observations around closest approach
    ca_offset_minutes = [-60, -30, -10, -5, 0, +5, +10, +30, +60]
    
    print(f"{'Rel. Time':<12s} {'UTC':<25s} {'Instrument':<15s} {'Target'}")
    print("-" * 70)
    
    instruments = ['JANUS', 'MAJIS', 'UVS', 'RIME', 'JANUS', 'MAJIS', 'SWI', 'GALA', 'JANUS']
    
    for i, offset in enumerate(ca_offset_minutes):
        obs_et = closest_approach_et + (offset * 60)
        rel_time = f"C/A {offset:+3d} min"
        utc = spice.et2utc(obs_et, 'C', 0)
        instrument = instruments[i]
        print(f"{rel_time:<12s} {utc:<25s} {instrument:<15s} Europa surface")
    
    print("\n✅ Timeline successfully generated for mission planning!")
    print("   This can be exported to scheduling systems for detailed planning.")
    
    spice.kclear()


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Execute all tutorial sections.
    """
    print("\n" + "="*70)
    print("🚀 SPICE TUTORIAL 1: TIME SYSTEMS & CONVERSIONS")
    print("="*70)
    print("\nDemonstrating time handling for ESA planetary mission operations")
    print("Author: Abubakr Ibrahim")
    print("Target Position: Space Operation Scientist at ESA ESAC")
    print("="*70)
    
    try:
        # Execute each demonstration
        demo_basic_time_conversions()
        demo_light_time_delays()
        demo_custom_time_formatting()
        demo_leapseconds_and_deltas()
        demo_mission_planning_scenario()
        
        # Summary
        print("\n\n" + "="*70)
        print("✅ TUTORIAL 1 COMPLETE!")
        print("="*70)
        print("\n📚 Skills Demonstrated:")
        print("  ✓ UTC ↔ ET conversions")
        print("  ✓ Light-time calculations for deep space communications")
        print("  ✓ Custom time formatting for mission documents")
        print("  ✓ Understanding leapseconds and time system relationships")
        print("  ✓ Complete mission planning scenario")
        print("\n🎯 Mission Relevance:")
        print("  These skills are essential for:")
        print("  • Coordinating observations across multiple spacecraft")
        print("  • Converting ground commands to spacecraft time")
        print("  • Understanding data timestamps and latency")
        print("  • Planning time-critical operations")
        print("\n🔜 Next: Tutorial 2 - Coordinate Frames & Transformations")
        print("="*70)
        
    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Always clear kernels
        spice.kclear()


if __name__ == "__main__":
    main()
