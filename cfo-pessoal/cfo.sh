#!/usr/bin/env bash
# Atalho: ./cfo.sh <comando>
cd "$(dirname "$0")" && exec python3 -m cfo "$@"
