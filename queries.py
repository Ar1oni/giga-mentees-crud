from db import get_connection
import psycopg


# ---------------------------------------------------------------------------
# Level 1 — CRUD
# ---------------------------------------------------------------------------

def create_mentee(full_name: str, email: str, cohort: str) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO mentees (full_name, email, cohort) VALUES (%s, %s, %s) RETURNING id",
                (full_name, email, cohort),
            )
            return cur.fetchone()[0]


def list_mentees() -> list[tuple]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, full_name, email, cohort, enrolled_on FROM mentees ORDER BY full_name")
            return cur.fetchall()


def update_mentee(mentee_id: int, new_cohort: str) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE mentees SET cohort = %s WHERE id = %s", (new_cohort, mentee_id))
            return cur.rowcount > 0


def delete_mentee(mentee_id: int) -> bool:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM mentees WHERE id = %s", (mentee_id,))
            return cur.rowcount > 0


# ---------------------------------------------------------------------------
# Level 2 — Part A: Read queries
# ---------------------------------------------------------------------------

def average_score_per_mentee() -> list[tuple]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    m.full_name,
                    ROUND(AVG(s.score * 100.0 / a.max_score), 2) AS avg_pct
                FROM mentees m
                JOIN assessment_scores s ON m.id = s.mentee_id
                JOIN assessments a ON a.id = s.assessment_id
                GROUP BY m.id, m.full_name
                ORDER BY m.full_name
            """)
            return cur.fetchall()


def mentees_below_threshold(threshold_pct: float) -> list[tuple]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    m.full_name,
                    ROUND(AVG(s.score * 100.0 / a.max_score), 2) AS avg_pct
                FROM mentees m
                JOIN assessment_scores s ON m.id = s.mentee_id
                JOIN assessments a ON a.id = s.assessment_id
                GROUP BY m.id, m.full_name
                HAVING AVG(s.score * 100.0 / a.max_score) < %s
                ORDER BY m.full_name
            """, (threshold_pct,))
            return cur.fetchall()


def assessment_summary() -> list[tuple]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    a.title,
                    COUNT(s.mentee_id)     AS num_mentees,
                    MAX(s.score)           AS highest,
                    MIN(s.score)           AS lowest,
                    ROUND(AVG(s.score), 2) AS average
                FROM assessments a
                JOIN assessment_scores s ON a.id = s.assessment_id
                GROUP BY a.id, a.title
                ORDER BY a.held_on
            """)
            return cur.fetchall()


# ---------------------------------------------------------------------------
# Level 2 — Part B: Transaction
# ---------------------------------------------------------------------------

def record_assessment_with_scores(title: str, max_score: int, held_on: str, scores_by_email: dict) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO assessments (title, max_score, held_on) VALUES (%s, %s, %s) RETURNING id",
                (title, max_score, held_on),
            )
            assessment_id = cur.fetchone()[0]

            for email, score in scores_by_email.items():
                cur.execute("SELECT id FROM mentees WHERE email = %s", (email,))
                row = cur.fetchone()
                if row is None:
                    raise ValueError(f"No mentee found with email: {email}")
                mentee_id = row[0]

                cur.execute(
                    "INSERT INTO assessment_scores (mentee_id, assessment_id, score) VALUES (%s, %s, %s)",
                    (mentee_id, assessment_id, score),
                )