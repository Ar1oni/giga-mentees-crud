import argparse
import sys
import psycopg
from queries import (
    create_mentee, list_mentees, update_mentee, delete_mentee,
    average_score_per_mentee, mentees_below_threshold,
    assessment_summary, record_assessment_with_scores,
)


# ---------------------------------------------------------------------------
# Mentee handlers
# ---------------------------------------------------------------------------

def handle_mentee_add(args):
    new_id = create_mentee(args.name, args.email, args.cohort)
    print(f"✅ Created mentee with id {new_id}.")

def handle_mentee_list(args):
    rows = list_mentees()
    if not rows:
        print("No mentees yet.")
        return
    for row in rows:
        print(f"  [{row[0]}] {row[1]} | {row[2]} | Cohort: {row[3]} | Enrolled: {row[4]}")

def handle_mentee_update(args):
    if update_mentee(args.id, args.cohort):
        print(f"✅ Mentee {args.id} updated to cohort '{args.cohort}'.")
    else:
        print(f"❌ No mentee found with id {args.id}.")
        sys.exit(1)

def handle_mentee_delete(args):
    if delete_mentee(args.id):
        print(f"✅ Mentee {args.id} deleted.")
    else:
        print(f"❌ No mentee found with id {args.id}.")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Report handlers
# ---------------------------------------------------------------------------

def handle_report_averages(args):
    rows = average_score_per_mentee()
    if not rows:
        print("No data yet.")
        return
    for name, avg in rows:
        print(f"  {name}: {avg}%")

def handle_report_below(args):
    rows = mentees_below_threshold(args.threshold)
    if not rows:
        print(f"No mentees below {args.threshold}%.")
        return
    for name, avg in rows:
        print(f"  {name}: {avg}%")

def handle_report_assessments(args):
    rows = assessment_summary()
    if not rows:
        print("No assessments yet.")
        return
    for title, num, highest, lowest, average in rows:
        print(f"  {title} | {num} mentees | High: {highest} Low: {lowest} Avg: {average}")


# ---------------------------------------------------------------------------
# Assessment handlers
# ---------------------------------------------------------------------------

def handle_assessment_record(args):
    # Parse "email:score email:score" into a dict
    scores_by_email = {}
    for pair in args.scores:
        try:
            email, score = pair.split(":")
            scores_by_email[email] = int(score)
        except ValueError:
            print(f"❌ Invalid score format '{pair}' — expected email:score.")
            sys.exit(1)

    try:
        record_assessment_with_scores(args.title, args.max, args.date, scores_by_email)
        print(f"✅ Assessment '{args.title}' recorded with {len(scores_by_email)} scores.")
    except ValueError as e:
        print(f"❌ {e}")
        sys.exit(1)


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(description="GigaAcademy Mentees Tracker")
    sub = parser.add_subparsers(dest="group", required=True)

    # --- mentee group ---
    mentee = sub.add_parser("mentee")
    mentee_sub = mentee.add_subparsers(dest="command", required=True)

    # mentee add
    p_add = mentee_sub.add_parser("add")
    p_add.add_argument("--name", required=True)
    p_add.add_argument("--email", required=True)
    p_add.add_argument("--cohort", required=True)
    p_add.set_defaults(func=handle_mentee_add)

    # mentee list
    p_list = mentee_sub.add_parser("list")
    p_list.set_defaults(func=handle_mentee_list)

    # mentee update
    p_update = mentee_sub.add_parser("update")
    p_update.add_argument("id", type=int)
    p_update.add_argument("--cohort", required=True)
    p_update.set_defaults(func=handle_mentee_update)

    # mentee delete
    p_delete = mentee_sub.add_parser("delete")
    p_delete.add_argument("id", type=int)
    p_delete.set_defaults(func=handle_mentee_delete)

    # --- report group ---
    report = sub.add_parser("report")
    report_sub = report.add_subparsers(dest="command", required=True)

    report_sub.add_parser("averages").set_defaults(func=handle_report_averages)
    
    p_below = report_sub.add_parser("below")
    p_below.add_argument("--threshold", type=float, required=True)
    p_below.set_defaults(func=handle_report_below)

    report_sub.add_parser("assessments").set_defaults(func=handle_report_assessments)

    # --- assessment group ---
    assessment = sub.add_parser("assessment")
    assessment_sub = assessment.add_subparsers(dest="command", required=True)

    p_record = assessment_sub.add_parser("record")
    p_record.add_argument("--title", required=True)
    p_record.add_argument("--max", type=int, required=True)
    p_record.add_argument("--date", required=True)
    p_record.add_argument("--scores", nargs="+", required=True)
    p_record.set_defaults(func=handle_assessment_record)

    return parser


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    parser = build_parser()
    args = parser.parse_args()
    try:
        args.func(args)
    except psycopg.errors.UniqueViolation:
        print("❌ Error: that email is already registered.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Something went wrong: {e}")
        sys.exit(1)