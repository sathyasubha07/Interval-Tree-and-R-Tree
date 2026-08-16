# ============================================================
# R-Tree - Input File Generator
# Run this ONCE to generate all 10 input files
# Each line = one rectangle: x1,y1,x2,y2
# ============================================================

import random
import os

# 10 input sizes (same as Assignment 2)
input_sizes = [1000, 5000, 10000, 25000, 40000, 50000, 60000, 75000, 90000, 100000]

# Create folder to store input files
os.makedirs("r_input_files", exist_ok=True)

print("Generating R-Tree input files...\n")

for size in input_sizes:
    filename = f"r_input_files/r_input_{size}.txt"

    with open(filename, 'w') as f:
        for _ in range(size):
            x1 = random.randint(1, 10000)
            y1 = random.randint(1, 10000)
            x2 = x1 + random.randint(1, 500)  # width
            y2 = y1 + random.randint(1, 500)  # height
            f.write(f"{x1},{y1},{x2},{y2}\n")

    print(f"  Saved -> {filename}  ({size} rectangles)")

print(f"\nAll 10 files saved in: {os.path.abspath('r_input_files')}")
print("Go to that folder and ZIP it!")
