"""
main.py — CLI entrypoint for the Resume Screening Agent.

Usage:
    python -m app.main --jd sample_data/job_description.txt \\
                        --resumes sample_data/resumes \\
                        --out output

See README.md for full setup instructions.
"""

import argparse
import csv
import json
import os
import sys

from app.parser import parse_resume, extract_text
from app.scorer import rank_candidates

SUPPORTED_EXTENSIONS = (".pdf", ".docx", ".txt")


def load_resumes(resumes_dir: str) -> list:
    parsed = []
    filenames = sorted(
        f for f in os.listdir(resumes_dir)
        if f.lower().endswith(SUPPORTED_EXTENSIONS)
    )

    if not filenames:
        print(f"No resume files found in {resumes_dir} (looked for {SUPPORTED_EXTENSIONS})")
        sys.exit(1)

    for filename in filenames:
        filepath = os.path.join(resumes_dir, filename)
        try:
            parsed.append(parse_resume(filepath))
            print(f"  parsed: {filename}")
        except Exception as e:
            print(f"  SKIPPED {filename}: {e}")

    return parsed


def write_csv(results: list, out_path: str):
    fieldnames = [
        "rank", "name", "filename", "email", "phone", "final_score",
        "semantic_score", "skill_score", "experience_score", "education_score",
        "experience_years", "education", "matching_skills", "missing_skills",
        "reasoning",
    ]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row = dict(r)
            row["matching_skills"] = "; ".join(row["matching_skills"])
            row["missing_skills"] = "; ".join(row["missing_skills"])
            writer.writerow(row)


def write_json(results: list, requirements: dict, out_path: str):
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"jd_requirements": requirements, "ranked_candidates": results}, f, indent=2)


def print_leaderboard(results: list):
    print("\n" + "=" * 78)
    print(f"{'Rank':<5}{'Name':<22}{'Score':<8}{'Skills':<8}{'Exp':<8}{'Edu':<8}")
    print("-" * 78)
    for r in results:
        print(
            f"{r['rank']:<5}{r['name'][:20]:<22}{r['final_score']:<8}"
            f"{r['skill_score']:<8}{r['experience_score']:<8}{r['education_score']:<8}"
        )
    print("=" * 78 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Resume Screening Agent")
    parser.add_argument("--jd", required=True, help="Path to the job description file (.txt/.pdf/.docx)")
    parser.add_argument("--resumes", required=True, help="Path to a folder of resume files")
    parser.add_argument("--out", default="output", help="Output directory for CSV/JSON results")
    args = parser.parse_args()

    if not os.path.exists(args.jd):
        print(f"Job description file not found: {args.jd}")
        sys.exit(1)
    if not os.path.isdir(args.resumes):
        print(f"Resumes folder not found: {args.resumes}")
        sys.exit(1)

    os.makedirs(args.out, exist_ok=True)

    print(f"Loading job description from {args.jd} ...")
    jd_text = extract_text(args.jd)

    print(f"Loading resumes from {args.resumes} ...")
    parsed_resumes = load_resumes(args.resumes)
    print(f"Parsed {len(parsed_resumes)} resume(s).\n")

    print("Scoring candidates against the job description ...")
    results, requirements = rank_candidates(jd_text, parsed_resumes)

    print_leaderboard(results)

    csv_path = os.path.join(args.out, "ranked_candidates.csv")
    json_path = os.path.join(args.out, "ranked_candidates.json")
    write_csv(results, csv_path)
    write_json(results, requirements, json_path)

    print(f"Results written to:\n  {csv_path}\n  {json_path}")


if __name__ == "__main__":
    main()
