#!/bin/bash
# Demo script for easy video recording

echo "=========================================="
echo "Starting Demo (Dry Run Mode)"
echo "=========================================="
echo ""
echo "Choose demo mode:"
echo "1) Single run (quick workflow demo)"
echo "2) Scheduled runs (demonstrate scheduling)"
echo "3) Executive report with historical data"
echo ""
read -p "Enter choice (1, 2, or 3): " choice

if [ "$choice" = "3" ]; then
    echo ""
    echo "Executive Report Demo:"
    echo "Shows 7-day historical breakdown with metrics"
    echo "Perfect for senior executive audience"
    echo ""
    read -p "Press Enter to start recording..."
    
    python main.py --reset --dry-run --demo-data --once
elif [ "$choice" = "2" ]; then
    echo ""
    echo "Scheduled runs demo:"
    echo "Will run 3 times with 10-second intervals"
    echo "Shows metrics updating between runs"
    echo ""
    read -p "Press Enter to start recording..."
    
    python main.py --reset --dry-run --runs 3 --interval 10
else
    echo ""
    echo "Single run demo:"
    echo "Shows complete workflow in one pass"
    echo ""
    read -p "Press Enter to start recording..."
    
    python main.py --reset --once --dry-run
fi

echo ""
echo "=========================================="
echo "Demo Complete"
echo "=========================================="
echo ""
echo "Press Enter to run again (or Ctrl+C to exit)..."
read

exec "$0"