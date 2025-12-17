#!/usr/bin/env python3
import requests
import json
import sys
import os
import time

CONTROLLER_IP = "" ###
USER_ID = sys.argv[1] if len(sys.argv) > 1 else "A"
WORKLOAD_FILE = "workload_100quanta.json"

def load_workload():
    with open(WORKLOAD_FILE) as f:
        all_workloads = json.load(f)
    user_key = f"user_{USER_ID}"
    
    return all_workloads[user_key]

def run_experiment():
    my_demands = load_workload()
    results = []
    
    print(f"Client {USER_ID} starting...")
    print(f"Controller: {CONTROLLER_IP}")
    print(f"Quanta: {len(my_demands)}")
    
    time.sleep(10)
    
    for quantum, demand in enumerate(my_demands):
        allocation = None
        attempts = 0
        
        while allocation is None:
            try:
                attempts += 1
                response = requests.post(
                    f"{CONTROLLER_IP}/allocate",
                    json={'user': USER_ID, 'demand': int(demand)},
                    timeout=60
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') != 'waiting':
                        allocation = data.get('allocation', 0)
                        credits = data.get('credits', 0)
                    else:
                        time.sleep(0.5)
                else:
                    time.sleep(1)

            except Exception as e:
                time.sleep(2)
        
        results.append({
            'quantum': quantum,
            'demand': int(demand),
            'allocation': allocation,
            'credits': credits
        })
        
        if quantum % 10 == 0:
            print(f"Q{quantum}: demand={demand}, alloc={allocation}, cred={credits}")

    output_file = f"results_user_{USER_ID}.json"
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    total_demand = sum(r['demand'] for r in results)
    total_alloc = sum(r['allocation'] for r in results)
    final_credits = results[-1]['credits'] if results else 0
    print(f"Total demand: {total_demand}")
    print(f"Total allocation: {total_alloc}")
    print(f"Final credits: {final_credits}")

if __name__ == '__main__':
    run_experiment()