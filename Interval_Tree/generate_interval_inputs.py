# ============================================================
# Interval Tree - Input File Generator
# Run this ONCE to generate all 10 input files
# ============================================================

import random
import os

# 10 input sizes (same as Assignment 2)
input_sizes = [1000, 5000, 10000, 25000, 40000, 50000, 60000, 75000, 90000, 100000]

# Create folder to store input files
os.makedirs("interval_input_files", exist_ok=True)

print("Generating interval input files...\n")

for size in input_sizes:
    filename = f"interval_input_files/interval_input_{size}.txt"

    with open(filename, 'w') as f:
        for _ in range(size):
            low  = random.randint(1, 10000)
            high = random.randint(low + 1, low + random.randint(1, 500))
            f.write(f"{low},{high}\n")

    print(f"  Saved -> {filename}  ({size} intervals)")

print(f"\nAll 10 files saved in: {os.path.abspath('interval_input_files')}")
print("Go to that folder and ZIP it!")
