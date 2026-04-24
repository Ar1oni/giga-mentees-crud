#!/bin/bash

case "$1" in
  up)
    docker compose up -d
    ;;
  down)
    docker compose down
    ;;
  seed)
    docker exec -i giga_mentees_db psql -U giga -d giga_mentees < sql/seed.sql
    ;;
  test)
    echo "Running smoke tests..."
    python app.py mentee list
    python app.py report averages
    python app.py report assessments
    python app.py report below --threshold 85
    ;;
  *)
    echo "Usage: bash tasks.sh {up|down|seed|test}"
    exit 1
    ;;
esac