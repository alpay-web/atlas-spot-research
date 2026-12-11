#!/bin/bash
cd "$(dirname "$0")/../.."; mkdir -p run; touch run/STOP; pkill -f "python3 -m lab.run"; pkill -f "lab.run 10"; echo durduruldu
