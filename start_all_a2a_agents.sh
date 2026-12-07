#!/usr/bin/env bash

echo "Starting PetCare AI A2A agents..."

python -m src.a2a.specialist_agents.breed_adoption &
PID_BREED=$!

python -m src.a2a.specialist_agents.health_care &
PID_HEALTH=$!

python -m src.a2a.specialist_agents.pet_budget &
PID_BUDGET=$!

python -m src.a2a.specialist_agents.travel_regulations &
PID_TRAVEL=$!

echo ""
echo "All four agent processes started."
echo "Press Ctrl+C to stop all agents."

trap 'echo "Stopping all agents..."; kill "$PID_BREED" "$PID_HEALTH" "$PID_BUDGET" "$PID_TRAVEL" 2>/dev/null; wait; exit' INT TERM

wait