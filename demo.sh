#!/bin/bash
# Demo script for easy video recording

echo "=========================================="
echo "Starting Demo (Dry Run Mode)"
echo "=========================================="
echo ""
echo "Press Enter to start recording..."
read

python main.py --reset --once --dry-run

echo ""
echo "=========================================="
echo "Demo Complete"
echo "=========================================="
echo ""
echo "Press Enter to run again (or Ctrl+C to exit)..."
read

exec "$0"