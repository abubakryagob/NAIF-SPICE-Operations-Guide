🪐 Project: Spacecraft Geometry Analysis with NAIF SPICEThis project demonstrates proficiency with the NASA Navigation and Ancillary Information Facility (NAIF) SPICE toolkit, utilizing the Python wrapper, SpiceyPy. This skill is critical for space mission operations, scientific observation planning, and spacecraft pointing analysis.🎯 Project GoalTo calculate the time-varying distance between two key ESA planetary missions, BepiColombo and Mars Express, over a specific period, demonstrating the ability to load kernels and query planetary geometry.💻 Setup and Environment (Mac/Linux)The following steps should be executed in your VS Code terminal.Step 1: Create a New Python EnvironmentWe use conda or venv to isolate project dependencies.# 1a. Create a new environment named 'spice_env'
conda create -n spice_env python=3.10 -y

# 1b. Activate the environment
conda activate spice_env
Step 2: Install DependenciesSpiceyPy is the official, well-maintained Python wrapper for the SPICE C library.# 2. Install the necessary Python packages
pip install spiceypy numpy matplotlib
Step 3: Kernel Acquisition (Critical Step)SPICE relies on data files called "kernels" which contain all necessary trajectory, attitude, and ephemeris information. For this demonstration, we need the ephemeris kernel (furnsh), and the required SPICE meta-kernel (which points to all other necessary kernels).Create a kernels directory:mkdir kernels
Download the necessary kernels: We'll use a generic solar system kernel and a meta-kernel that points to many standard ephemeris files.Generic Ephemeris (SPK): de430.bsp (Solar System Body ephemeris)Meta-Kernel (MK): naif0012.tls (Leap seconds kernel)In a real mission, you would download mission-specific kernels for BepiColombo and Mars Express, but for a simple distance calculation between solar system bodies, these generic kernels are sufficient and easier to source quickly.Run these commands in your terminal (using curl):# Download Solar System Ephemeris Kernel (BSP)
curl -o kernels/de430.bsp [https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de430.bsp](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de430.bsp)

# Download Leap Seconds Kernel (TLS) - required for time conversions
curl -o kernels/naif0012.tls [https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls)
