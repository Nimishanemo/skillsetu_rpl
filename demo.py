"""
Command-line demo: runs the full RPL pipeline on the sample candidates.

    python demo.py
"""

import sys

from rpl.assessor import RPLAssessor, report_markdown
from rpl.samples import SAMPLE_CANDIDATES

sys.stdout.reconfigure(encoding="utf-8")


def main():
    a = RPLAssessor()
    for name, c in SAMPLE_CANDIDATES.items():
        prof = a.analyze_profile(c["profile"])
        print("=" * 80)
        print(name)
        print(f"  mapped to {prof['title']} ({prof['qp_id']}) conf={prof['confidence']:.2f}, "
              f"{prof['years_experience']} yrs, skills: {[s['skill'] for s in prof['skills']]}")
        qs = a.select_questions(prof["qp_id"], prof["nos_evidence"])
        answers = {q["question_id"]: c["answers"].get(q["question_id"], "") for q in qs}
        rep = a.build_report(prof, answers, candidate_name=name.split(" - ")[0])
        print(report_markdown(rep))


if __name__ == "__main__":
    main()
