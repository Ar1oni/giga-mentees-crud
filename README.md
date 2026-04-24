# GigaAcademy Mentees Tracker

A command-line tool to manage mentees and assessment scores, built with Python and PostgreSQL.

## Requirements

- Python 3.11+
- Docker Desktop

## Setup

1. Clone the repo and `cd` into it
2. Create a virtual environment:
```bash
   python -m venv .venv
```
3. Activate it:
   - Windows: `.venv\Scripts\activate`
   - Mac/Linux: `source .venv/bin/activate`
4. Install dependencies:
```bash
   pip install -r requirements.txt
```
5. Copy the environment file:
```bash
   cp .env.example .env
```
6. Start the database:
```bash
   docker compose up -d
```
7. Seed the database:
```bash
   docker exec -i giga_mentees_db psql -U giga -d giga_mentees < sql/seed.sql
```

## How to Run

```bash
python app.py mentee list
python app.py mentee add --name "Your Name" --email you@example.com --cohort B5
python app.py mentee update 1 --cohort B6
python app.py mentee delete 1

python app.py report averages
python app.py report below --threshold 85
python app.py report assessments

python app.py assessment record --title "Month 1" --max 100 --date 2026-04-10 --scores blend@example.com:92 dren@example.com:88
```

## Tasks

```bash
bash tasks.sh up      # start the database
bash tasks.sh down    # stop the database
bash tasks.sh seed    # seed test data
bash tasks.sh test    # run smoke tests
```

## Level Completed

Both Level 1 and Level 2 (Parts A, B, and C).

## What Was Hard

Parameterised queries took some getting used to — the instinct is to use f-strings but that would be a SQL injection vulnerability. Understanding transactions and how psycopg v3 auto-commits and auto-rolls back inside a `with` block was also tricky at first. Getting the argparse subparsers wired up correctly took some trial and error, especially handling nested subcommands like `mentee add` and `report below`. Overall the biggest challenge was understanding how all the pieces — Docker, PostgreSQL, Python, and the environment variables — connect together.