import numpy as np
import os
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

def get_particle_positions(height=1.0, radius=0.35, num_particles=140, particle_radius=0.03):
    """Return raw particle positions and colors for high-performance 3D rendering."""
    # Ensure values are within reasonable physical bounds
    height = max(0.1, min(height, 5.0))
    radius = max(0.1, min(radius, 2.0))
    num_particles = max(1, min(num_particles, 2000))
    
    np.random.seed(42)
    positions = []
    for _ in range(num_particles):
        while True:
            x = np.random.uniform(-radius, radius)
            y = np.random.uniform(-radius, radius)
            # Check cylinder constraint
            if np.sqrt(x**2 + y**2) <= radius - particle_radius:
                break
        z = np.random.uniform(particle_radius, height - particle_radius)
        positions.append([float(x), float(y), float(z)])
    
    return positions

def generate_3d_dem_image(elev=20, azim=45):
    """Run a fast miniature DEM simulation and export a Matplotlib 3D visualization with custom view."""
    height = 1.0
    radius = 0.35
    num_particles = 140
    particle_radius = 0.03
    
    # Static data for consistency across rotations
    np.random.seed(42)
    positions = []
    for _ in range(num_particles):
        while True:
            x = np.random.uniform(-radius, radius)
            y = np.random.uniform(-radius, radius)
            if np.sqrt(x**2 + y**2) <= radius - particle_radius:
                break
        z = np.random.uniform(particle_radius, height - particle_radius)
        positions.append([x, y, z])
    
    positions = np.array(positions, dtype=np.float64)
    
    # Plotting with Matplotlib - Scientific Look
    fig = plt.figure(figsize=(9, 8))
    ax = fig.add_subplot(111, projection='3d')
    
    # Style tweaks
    plt.rcParams.update({'font.size': 9})
    
    # Scatter plot for particles
    scatter = ax.scatter(positions[:,0], positions[:,1], positions[:,2], 
                         c=positions[:,2], cmap='viridis', 
                         s=80, edgecolors='black', linewidth=0.5, alpha=0.8)
    
    # Set view and labels
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", labelpad=10)
    ax.set_ylabel("Y (mm)", labelpad=10)
    ax.set_zlabel("Height (mm)", labelpad=10)
    
    ax.set_xlim([-0.4, 0.4])
    ax.set_ylim([-0.4, 0.4])
    ax.set_zlim([0, 1.1])
    
    plt.title(f"3D DEM Particle State\n(Elevation: {elev}°, Azimuth: {azim}°)", pad=20)
    
    # Save the plot
    from config import PLOTS_DIR
    filename = f"3d_dem_{elev}_{azim}.png"
    out_path = os.path.join(PLOTS_DIR, filename)
    plt.savefig(out_path, dpi=120, bbox_inches='tight')
    plt.close(fig)
    
    return filename
