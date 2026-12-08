import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import random

# 1. Setup Fixed Constraints
max_steps = 120     # Total generations per loop
fps = 20            # Animation speed

# Arrays to hold data for the CURRENT running loop
pop_A_current = []
pop_B_current = []
r_history_current = []

# 2. Setup Figure and Axes
fig, ax = plt.subplots(figsize=(11, 6))
ax.set_xlim(0, max_steps)
ax.set_ylim(0, 1)
ax.set_xlabel("Generations / Time Steps (n)", fontsize=12)
ax.set_ylabel("Population Ratio (x)", fontsize=12)
ax.grid(True, alpha=0.3)

# Initialize blank graphics lines
line_A, = ax.plot([], [], 'b-o', alpha=0.7, label="Population A")
line_B, = ax.plot([], [], 'r--x', alpha=0.7, label="Population B")

# Setup text overlays for real-time telemetry
text_telemetry = ax.text(1, 0.88, '', fontsize=10, fontfamily='monospace',
                         bbox=dict(facecolor='white', alpha=0.8, edgecolor='gray'))

ax.legend(loc='lower left')

# 3. The Core Animation and Calculation Engine
def update(frame):
    global pop_A_current, pop_B_current, r_history_current
    
    # --- RESET ON NEW LOOP ---
    # When Matplotlib restarts the loop (frame == 0), randomize the parameters
    if frame == 0:
        pop_A_current.clear()
        pop_B_current.clear()
        r_history_current.clear()
        
        # Pick a random starting r between 2.6 and 3.0
        start_r = round(random.uniform(2.6, 3.0), 3)
        # Pick a random growth rate per step between 0.012 and 0.022
        r_growth = round(random.uniform(0.012, 0.022), 4)
        
        # Pick a random starting population between 0.2 and 0.7
        x_A_init = round(random.uniform(0.2, 0.7), 4)
        # Create a microscopic butterfly effect variance (between 0.0001 and 0.0005)
        variance = round(random.uniform(0.0001, 0.0005), 5)
        x_B_init = x_A_init + variance
        
        # Store these parameters as object attributes on the update function to access them later
        update.start_r = start_r
        update.r_growth = r_growth
        update.x_A_init = x_A_init
        update.variance = variance
        
        # Seed the first frame
        pop_A_current.append(x_A_init)
        pop_B_current.append(x_B_init)
        r_history_current.append(start_r)
        
    # --- CALCULATION STEP ---
    # Compute data point on-the-fly for frames > 0
    elif frame < max_steps:
        prev_A = pop_A_current[-1]
        prev_B = pop_B_current[-1]
        prev_r = r_history_current[-1]
        
        # Apply the logistic map formula
        next_A = prev_r * prev_A * (1 - prev_A)
        next_B = prev_r * prev_B * (1 - prev_B)
        next_r = min(4.0, prev_r + update.r_growth)
        
        pop_A_current.append(next_A)
        pop_B_current.append(next_B)
        r_history_current.append(next_r)

    # --- GRAPHICS RENDERING ---
    x_axis = np.arange(frame + 1)
    current_r = r_history_current[-1]
    current_diff = abs(pop_A_current[-1] - pop_B_current[-1])
    
    # Update line visuals
    line_A.set_data(x_axis, pop_A_current)
    line_B.set_data(x_axis, pop_B_current)
    
    # Update labels to show the current loop's random seed parameters
    line_A.set_label(f"Pop A ($x_0 = {update.x_A_init:.4f}$)")
    line_B.set_label(f"Pop B ($x_0 = {update.x_A_init + update.variance:.5f}$)")
    ax.legend(loc='lower left')
    
    # Update dashboard text box
    text_telemetry.set_text(
        f"Generation   : {frame}\n"
        f"Current r    : {current_r:.4f}\n"
        f"Growth Rate  : +{update.r_growth:.4f}/step\n"
        f"Tracking Gap : {current_diff:.6f}"
    )
    
    # Adjust dynamic title states
    if current_r < 3.0:
        ax.set_title("Stage 1: Stable Order", fontsize=13, color='green', weight='bold')
    elif current_r < 3.44:
        ax.set_title("Stage 2: Period Doubling (Oscillations)", fontsize=13, color='darkorange', weight='bold')
    elif current_r < 3.57:
        ax.set_title("Stage 3: Cascade Regime", fontsize=13, color='red', weight='bold')
    else:
        ax.set_title("Stage 4: Pure Chaos (The Butterfly Effect)", fontsize=13, color='purple', weight='bold')
        
    return line_A, line_B, text_telemetry

# 4. Run the Continuous Loop Animation
# repeat=True tells it to restart frame back to 0 once max_steps is hit
ani = FuncAnimation(fig, update, frames=max_steps, interval=1000//fps, repeat=True, blit=False)

plt.show()

