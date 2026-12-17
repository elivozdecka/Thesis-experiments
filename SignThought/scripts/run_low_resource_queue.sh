#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"
mkdir -p logs

QUEUE_LOG="logs/low_resource_queue.log"
STATUS_FILE="logs/low_resource_queue_status.txt"

echo "Queue started: $(date)" | tee -a "$QUEUE_LOG"
echo "Project: $PWD" | tee -a "$QUEUE_LOG"

# Run all 27 low-resource conditions.
for pct in 10 20 30 40 50 60 70 80 90; do
    for seed in 42 123 1234; do

        name="${pct}pct_seed${seed}"
        config="configs/low_resource/phoenix14t_${name}.yaml"
        outdir="experiment_results/low_resource_runs/${name}"
        runlog="logs/${name}.log"

        if [[ ! -f "$config" ]]; then
            echo "ERROR: Missing config $config" | tee -a "$QUEUE_LOG"
            exit 1
        fi

        if [[ -e "$outdir" ]]; then
            echo "ERROR: Output directory already exists: $outdir" | tee -a "$QUEUE_LOG"
            echo "Queue stopped to avoid overwriting results." | tee -a "$QUEUE_LOG"
            exit 1
        fi

        echo "RUNNING: $name at $(date)" | tee -a "$QUEUE_LOG"
        echo "RUNNING $name $(date)" > "$STATUS_FILE"

        if python -u -m main.training "$config" --gpu_id 0 > "$runlog" 2>&1; then
            echo "SUCCESS: $name at $(date)" | tee -a "$QUEUE_LOG"
            echo "SUCCESS $name $(date)" > "$STATUS_FILE"
        else
            code=$?
            echo "FAILED: $name (exit code $code) at $(date)" | tee -a "$QUEUE_LOG"
            echo "FAILED $name exit_code=$code $(date)" > "$STATUS_FILE"
            echo "Queue stopped. Inspect $runlog before deciding whether to resume." | tee -a "$QUEUE_LOG"
            exit "$code"
        fi
    done
done

echo "ALL REMAINING RUNS COMPLETED: $(date)" | tee -a "$QUEUE_LOG"
echo "ALL_COMPLETED $(date)" > "$STATUS_FILE"
