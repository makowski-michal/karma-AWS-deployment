#!/bin/bash
KEY_PATH="./my-key.pem"
CONTROLLER_IP="" ###

CLIENT_IPS=(
    ###
    ###
    ###
    ###
    ###
)

CLIENT_IDS=("A" "B" "C" "D" "E")

ssh -i "$KEY_PATH" -T ubuntu@"$CONTROLLER_IP" << 'EOF'
    pkill -f controller.py
    sleep 2
    cd /home/ubuntu
    nohup /home/ubuntu/myenv/bin/python3 controller.py > controller.log 2>&1 &
    
    sleep 3
EOF

for i in "${!CLIENT_IPS[@]}"; do
    IP="${CLIENT_IPS[$i]}"
    ID="${CLIENT_IDS[$i]}"
    
    CHECK=$(ssh -i "$KEY_PATH" -T ubuntu@"$IP" \
        "test -f client.py && test -f workload_100quanta.json && echo OK")
    
    if [ "$CHECK" != "OK" ]; then
        exit 1
    fi
done

PIDS=()

for i in "${!CLIENT_IPS[@]}"; do
    IP="${CLIENT_IPS[$i]}"
    ID="${CLIENT_IDS[$i]}"
    
    ssh -i "$KEY_PATH" -T ubuntu@"$IP" \
        "cd /home/ubuntu && /home/ubuntu/client_env/bin/python3 client.py $ID" \
        > "client_${ID}_output.log" 2>&1 &
    
    PIDS+=($!)
done

for i in "${!PIDS[@]}"; do
    wait ${PIDS[$i]}
done

for i in "${!CLIENT_IPS[@]}"; do
    IP="${CLIENT_IPS[$i]}"
    ID="${CLIENT_IDS[$i]}"
    
    scp -q -i "$KEY_PATH" \
        ubuntu@"$IP":~/results_user_${ID}.json \
        ./results_user_${ID}.json
    
    if [ -f "results_user_${ID}.json" ]; then
        TOTAL_DEMAND=$(python3 -c "import json; d=json.load(open('results_user_${ID}.json')); print(sum(r['demand'] for r in d))")
        TOTAL_ALLOC=$(python3 -c "import json; d=json.load(open('results_user_${ID}.json')); print(sum(r['allocation'] for r in d))")
        
        echo "Client $ID: demand=$TOTAL_DEMAND alloc=$TOTAL_ALLOC"
    fi
done