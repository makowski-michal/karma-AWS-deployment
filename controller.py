#!/usr/bin/env python3
from flask import Flask, request, jsonify
import threading

from allocator import Allocator
from maxmin import MaxMinAllocator
from static import StaticAllocator

app = Flask(__name__)

CAPACITY = 40
ALGORITHM = 'karma'

current_demands = {}
demand_history = {}
quantum = 0
pending_allocations = {}
pending_credits = {} 
lock = threading.Lock()

@app.route('/allocate', methods=['POST'])
def allocate():
    global quantum, current_demands, demand_history, pending_allocations, pending_credits
    
    data = request.json
    user = data['user']
    demand = data['demand']
    
    with lock:
        if user in pending_allocations:
            alloc = pending_allocations[user]
            cred = pending_credits.get(user, 0)
            
            del pending_allocations[user]
            if user in pending_credits:
                del pending_credits[user]
                
            return jsonify({
                'user': user,
                'allocation': alloc,
                'credits': cred,
                'quantum': quantum - 1
            })
        
        current_demands[user] = demand
        
        if user not in demand_history:
            demand_history[user] = []
        
        expected_users = ['A', 'B', 'C', 'D', 'E']
        
        if set(current_demands.keys()) == set(expected_users):
            for u in expected_users:
                demand_history[u].append(current_demands[u])
            
            try:
                if ALGORITHM == 'karma':
                    allocator = Allocator(
                        demands=demand_history,
                        total_blocks=CAPACITY,
                        init_credits=5000,
                        public_blocks=20,
                        inflation=10 
                    )
                elif ALGORITHM == 'maxmin':
                    allocator = MaxMinAllocator(
                        demands=demand_history,
                        total_blocks=CAPACITY
                    )
                else:
                    allocator = StaticAllocator(
                        demands=demand_history,
                        total_blocks=CAPACITY
                    )
                
                all_allocations = allocator.compute()
                
                current_allocations = {
                    u: int(all_allocations[u][-1]) 
                    for u in expected_users
                }
                
                current_credits = {}
                if hasattr(allocator, 'credit_map'):
                    for u in expected_users:
                        current_credits[u] = int(allocator.credit_map.get(u, 0))
                else:
                    for u in expected_users:
                        current_credits[u] = 0
                
                total_demand = sum(current_demands.values())
                total_alloc = sum(current_allocations.values())
                print(f"Q{quantum:3d} | demand={total_demand:3d} alloc={total_alloc:3d}")
                
                for u in expected_users:
                    if u != user:
                        pending_allocations[u] = current_allocations[u]
                        pending_credits[u] = current_credits[u]
                
                current_demands = {}
                result_quantum = quantum
                quantum += 1
                
                return jsonify({
                    'user': user,
                    'allocation': current_allocations[user],
                    'credits': current_credits[user],
                    'quantum': result_quantum
                })
            
            except Exception as e:
                print(f"ERROR Q{quantum}: {e}")
                current_demands = {}
                quantum += 1
                return jsonify({
                    'user': user,
                    'allocation': 0,
                    'credits': 0,
                    'quantum': quantum - 1
                })
        
        else:
            return jsonify({
                'user': user,
                'allocation': 0,
                'credits': 0,
                'quantum': quantum,
                'status': 'waiting'
            })

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'quantum': quantum})

@app.route('/reset', methods=['POST'])
def reset():
    global quantum, current_demands, demand_history, pending_allocations, pending_credits
    with lock:
        quantum = 0
        current_demands = {}
        demand_history = {}
        pending_allocations = {}
        pending_credits = {}
    return jsonify({'status': 'reset'})

if __name__ == '__main__':
    print(f"Algorithm: {ALGORITHM}")
    print(f"Capacity: {CAPACITY}")
    print("Listening on :5000")
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)