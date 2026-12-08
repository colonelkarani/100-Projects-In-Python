import numpy as np
import matplotlib.pyplot as plt

# 1. Setup parameters
n_steps = 1000       # Total iterations per r value
last_steps = 100     # Only plot the last 100 iterations (long-term behavior)
r_resolution = 10000 # Number of r values to test

# Generate r values from 2.5 to 4.0
r_values = np.linspace(2.5, 4.0, r_resolution)

# Initialize starting population (must be between 0 and 1)
x = 0.5 * np.ones(r_resolution)

plt.figure(figsize=(10, 7), dpi=150)

# 2. Iterate the logistic map
for i in range(n_steps):
    x = r_values * x * (1 - x)
    
    # 3. Plot only the final steady-state iterations
    if i >= (n_steps - last_steps):
        plt.plot(r_values, x, ',k', alpha=0.1) # ',k' draws pixel-sized black dots

# 4. Polish the plot
plt.title("Logistic Map Bifurcation Diagram", fontsize=14)
plt.xlabel("Growth Rate (r)", fontsize=12)
plt.ylabel("Long-term Population Ratio (x)", fontsize=12)
plt.xlim(2.5, 4.0)
plt.grid(True, alpha=0.3)
plt.show()

