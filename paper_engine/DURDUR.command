#!/bin/bash
cd "$(dirname "$0")"
touch run/STOP
pkill -f "atlas_paper.main" ; echo "Durduruldu."
