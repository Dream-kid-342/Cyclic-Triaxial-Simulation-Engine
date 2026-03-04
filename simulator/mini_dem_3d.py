import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.animation import FuncAnimation

# --------------------------------------------------
# SIMULATION PARAMETERS
# --------------------------------------------------
height = 1.0
radius = 0.35
num_particles = 140
particle_radius = 0.03

kn = 8000                 # normal stiffness
damping = 0.995           # velocity damping
axial_velocity = -0.0015  # top platen velocity
dt = 0.01

# --------------------------------------------------
# INITIALIZE PARTICLES
# --------------------------------------------------
positions = []
velocities = []

for _ in range(num_particles):
    while True:
        x = np.random.uniform(-radius, radius)
        y = np.random.uniform(-radius, radius)
        if np.sqrt(x**2 + y**2) <= radius - particle_radius:
            break
    z = np.random.uniform(particle_radius, height - particle_radius)
    positions.append([x, y, z])
    velocities.append([0, 0, 0])

positions = np.array(positions, dtype=np.float64)
velocities = np.array(velocities, dtype=np.float64)

initial_height = height

# --------------------------------------------------
# SETUP FIGURE
# --------------------------------------------------
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection='3d')

ax.set_xlim(-radius, radius)
ax.set_ylim(-radius, radius)
ax.set_zlim(0, height)

scatter = ax.scatter(positions[:,0],
                     positions[:,1],
                     positions[:,2],
                     s=70)

plt.title("Mini-DEM 3D Triaxial Compression Simulation")

# --------------------------------------------------
# SIMULATION UPDATE FUNCTION
# --------------------------------------------------
def update(frame):
    global positions, velocities, height

    forces = np.zeros_like(positions)

    # -------------------------------
    # PARTICLE-PARTICLE CONTACT
    # -------------------------------
    for i in range(num_particles):
        for j in range(i+1, num_particles):
            delta = positions[j] - positions[i]
            dist = np.linalg.norm(delta)

            overlap = 2*particle_radius - dist
            if overlap > 0:
                normal = delta / (dist + 1e-9)
                force = kn * overlap * normal
                forces[i] -= force
                forces[j] += force

    # -------------------------------
    # RADIAL CYLINDER WALL
    # -------------------------------
    for i in range(num_particles):
        x, y, z = positions[i]
        r = np.sqrt(x**2 + y**2)

        if r + particle_radius > radius:
            normal = np.array([x, y, 0]) / (r + 1e-9)
            overlap = r + particle_radius - radius
            forces[i] -= kn * overlap * normal

    # -------------------------------
    # BOTTOM WALL
    # -------------------------------
    for i in range(num_particles):
        if positions[i,2] - particle_radius < 0:
            overlap = particle_radius - positions[i,2]
            forces[i,2] += kn * overlap

    # -------------------------------
    # TOP WALL (MOVING DOWNWARD)
    # -------------------------------
    height += axial_velocity

    for i in range(num_particles):
        if positions[i,2] + particle_radius > height:
            overlap = positions[i,2] + particle_radius - height
            forces[i,2] -= kn * overlap

    # -------------------------------
    # INTEGRATE MOTION
    # -------------------------------
    velocities += forces * dt
    velocities *= damping
    positions += velocities * dt

    # -------------------------------
    # UPDATE PLOT
    # -------------------------------
    scatter._offsets3d = (
        positions[:,0],
        positions[:,1],
        positions[:,2]
    )

    # -------------------------------
    # PRINT STRESS-STRAIN INFO
    # -------------------------------
    if frame % 25 == 0:
        axial_strain = (initial_height - height) / initial_height
        avg_vertical_force = np.mean(np.abs(forces[:,2]))
        print(f"Frame {frame} | Axial Strain: {axial_strain:.4f} | Avg Vertical Force: {avg_vertical_force:.2f}")

    return scatter,

# --------------------------------------------------
# RUN ANIMATION
# --------------------------------------------------
ani = FuncAnimation(fig, update, frames=600, interval=30)
plt.show()
