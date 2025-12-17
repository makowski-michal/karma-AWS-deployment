#!/usr/bin/env python3
import json
import numpy as np

def generate_pattern(pattern_type, n_quanta=100):
    """Generate demand pattern"""
    
    if pattern_type == 'bursty':
        # Realistic: Variable spike heights
        demands = []
        baseline = 5
        for i in range(n_quanta):
            if i % 20 < 3:  # 3-quantum burst every 20
                spike = np.random.randint(22, 28)  # Variable 22-27
                demands.append(spike)
            else:
                noise = np.random.randint(-1, 2)
                demands.append(max(1, baseline + noise))
        return demands
    
    elif pattern_type == 'periodic':
        # Sine wave with noise
        return [
            max(1, int(10 + 5*np.sin(2*np.pi*t/25) + np.random.randint(-1, 2)))
            for t in range(n_quanta)
        ]
    
    elif pattern_type == 'stable':
        # Stable with slow drift
        base = 7
        demands = []
        for t in range(n_quanta):
            drift = np.sin(t / 50) * 1.5  # Slow drift
            noise = np.random.randint(-1, 2)
            demands.append(max(1, int(base + drift + noise)))
        return demands
    
    elif pattern_type == 'mixed':
        # Periodic base + random bursts
        demands = [int(10 + 5*np.sin(2*np.pi*t/25)) for t in range(n_quanta)]
        # Add 5 random bursts
        for _ in range(5):
            burst_time = np.random.randint(0, n_quanta-3)
            demands[burst_time:burst_time+3] = [28, 28, 28]
        return demands
    
    else:  # random
        return [np.random.randint(3, 15) for _ in range(n_quanta)]

# Generate for 5 users
workload = {
    'user_A': generate_pattern('bursty'),
    'user_B': generate_pattern('periodic'),
    'user_C': generate_pattern('stable'),
    'user_D': generate_pattern('random'),
    'user_E': generate_pattern('mixed')
}

# Save
output_file = 'workload_100quanta.json'
with open(output_file, 'w') as f:
    json.dump(workload, f, indent=2)

print(f"Generated workload: {output_file}")

# Statistics
for user, demands in workload.items():
    mean = np.mean(demands)
    std = np.std(demands)
    cv = std / mean
    print(f"{user}: mean={mean:5.1f}, std={std:4.1f}, cv={cv:.2f}, "
          f"min={min(demands):2d}, max={max(demands):2d}")

print("="*60)
print(f"Total system demand per quantum:")
print(f"  Mean: {sum(np.mean(d) for d in workload.values()):.1f}")
print(f"  Peak: {max(sum(workload[u][q] for u in workload) for q in range(100))}")
print(f"System capacity: 100")
print("="*60)