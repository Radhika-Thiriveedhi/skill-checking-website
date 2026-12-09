"""Analytics, skill reports, organization metrics, and ReportLab PDF report exports."""

import csv
import os
from flask import current_app
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from extensions import db
from app.models.assessment import Assessment
from app.models.assessment_attempt import AssessmentAttempt
from app.models.evaluation import Evaluation
from app.models.organization import Organization
from app.models.project_submission import ProjectSubmission
from app.models.skill import Skill
from app.models.skill_verification import SkillVerification
from app.models.user import User
from app.utils.date_helpers import format_date, utc_now
from app.utils.validators import sanitize_csv_cell


def build_candidate_report(candidate_id: int) -> dict:
    """Compile candidate skill scores, attempts, evaluations, and verifications."""
    candidate = db.session.get(User, candidate_id)
    attempts = AssessmentAttempt.query.filter_by(candidate_id=candidate_id).order_by(
        AssessmentAttempt.started_at.desc()
    ).all()
    submissions = ProjectSubmission.query.filter_by(candidate_id=candidate_id).order_by(
        ProjectSubmission.submitted_at.desc()
    ).all()
    evaluations = Evaluation.query.filter_by(candidate_id=candidate_id).order_by(
        Evaluation.evaluated_at.desc()
    ).all()
    verifications = SkillVerification.query.filter_by(
        candidate_id=candidate_id, status="verified"
    ).order_by(SkillVerification.verified_at.desc()).all()

    completed = [a for a in attempts if a.status in ("submitted", "graded")]
    avg_test = round(sum(a.percentage for a in completed) / len(completed), 1) if completed else 0.0
    avg_practical = round(sum(e.percentage for e in evaluations) / len(evaluations), 1) if evaluations else 0.0

    # Skill-wise combined chart breakdown
    skill_scores = {}
    for a in completed:
        if a.assessment and a.assessment.skill:
            skill_scores.setdefault(a.assessment.skill.name, []).append(a.percentage)
    for e in evaluations:
        if e.submission and e.submission.task and e.submission.task.skill:
            skill_scores.setdefault(e.submission.task.skill.name, []).append(e.percentage)

    skill_breakdown = [
        {"skill": k, "avg_score": round(sum(vals) / len(vals), 1), "records": len(vals)}
        for k, vals in sorted(skill_scores.items())
    ]

    return {
        "candidate": candidate,
        "attempts": attempts,
        "submissions": submissions,
        "evaluations": evaluations,
        "verifications": verifications,
        "avg_test_score": avg_test,
        "avg_practical_score": avg_practical,
        "pass_rate": round(
            (sum(1 for a in completed if a.passed) / len(completed)) * 100.0, 1
        ) if completed else 0.0,
        "skill_breakdown": skill_breakdown,
    }


def build_assessment_report(assessment_id: int) -> dict:
    """Compile completion stats and score distribution for an assessment."""
    assessment = db.session.get(Assessment, assessment_id)
    attempts = AssessmentAttempt.query.filter_by(assessment_id=assessment_id).order_by(
        AssessmentAttempt.started_at.desc()
    ).all()
    completed = [a for a in attempts if a.status in ("submitted", "graded")]
    avg_score = round(sum(a.percentage for a in completed) / len(completed), 1) if completed else 0.0
    pass_count = sum(1 for a in completed if a.passed)
    pass_rate = round((pass_count / len(completed)) * 100.0, 1) if completed else 0.0

    bands = {"90-100%": 0, "75-89%": 0, "60-74%": 0, "Below 60%": 0}
    for a in completed:
        if a.percentage >= 90:
            bands["90-100%"] += 1
        elif a.percentage >= 75:
            bands["75-89%"] += 1
        elif a.percentage >= 60:
            bands["60-74%"] += 1
        else:
            bands["Below 60%"] += 1

    return {
        "assessment": assessment,
        "attempts": attempts,
        "completed_count": len(completed),
        "avg_score": avg_score,
        "pass_count": pass_count,
        "pass_rate": pass_rate,
        "score_bands": bands,
    }


def build_skill_analysis() -> list[dict]:
    """Compute platform-wide verification demand and average scores per skill."""
    skills = Skill.query.order_by(Skill.name.asc()).all()
    rows = []
    for skill in skills:
        verifs = SkillVerification.query.filter_by(skill_id=skill.id, status="verified").all()
        attempts = (
            AssessmentAttempt.query.join(Assessment)
            .filter(Assessment.skill_id == skill.id, AssessmentAttempt.status.in_(["submitted", "graded"]))
            .all()
        )
        avg_score = round(sum(a.percentage for a in attempts) / len(attempts), 1) if attempts else 0.0
        rows.append(
            {
                "skill": skill,
                "verified_count": len(verifs),
                "attempt_count": len(attempts),
                "avg_score": avg_score,
            }
        )
    return rows


def build_organization_report(organization_id: int | None = None) -> dict:
    """Aggregate organization-level talent and verification metrics."""
    orgs = Organization.query.order_by(Organization.name.asc()).all()
    target_org = db.session.get(Organization, organization_id) if organization_id else (orgs[0] if orgs else None)

    verifications_q = SkillVerification.query.filter_by(status="verified")
    assessments_q = Assessment.query
    if target_org:
        verifications_q = verifications_q.filter_by(organization_id=target_org.id)
        assessments_q = assessments_q.filter_by(organization_id=target_org.id)

    return {
        "organizations": orgs,
        "organization": target_org,
        "verified_records": verifications_q.order_by(SkillVerification.verified_at.desc()).all(),
        "assessments": assessments_q.all(),
        "total_candidates": User.query.filter_by(role="candidate").count(),
        "total_submissions": ProjectSubmission.query.count(),
    }


def _create_report_canvas(pdf_path: str, banner_hex: str, title: str, subtitle: str):
    w, h = A4
    c = canvas.Canvas(pdf_path, pagesize=A4)
    c.setFillColor(colors.HexColor("#FAF8F5"))
    c.rect(0, 0, w, h, fill=1, stroke=0)
    c.setFillColor(colors.HexColor(banner_hex))
    c.rect(0, h - 88, w, 88, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#FAF8F5"))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(42, h - 42, title)
    c.setFont("Helvetica", 11)
    c.drawString(42, h - 64, subtitle)
    return c, h


def export_candidate_report_pdf(candidate_id: int) -> str:
    """Export a clean warm-toned PDF candidate performance report."""
    report = build_candidate_report(candidate_id)
    candidate = report["candidate"]
    export_dir = current_app.config["CANDIDATE_REPORT_DIR"]
    os.makedirs(export_dir, exist_ok=True)
    pdf_path = os.path.join(export_dir, f"candidate_{candidate.id}_report.pdf")

    c, h = _create_report_canvas(
        pdf_path,
        "#1B4D3E",
        "SkillProof · Candidate Performance Dossier",
        f"Candidate: {candidate.full_name} (@{candidate.username}) · Generated {format_date(utc_now())}",
    )

    y = h - 125
    c.setFillColor(colors.HexColor("#1C1917"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(42, y, "Executive Metrics")
    y -= 22
    c.setFont("Helvetica", 11)
    c.setFillColor(colors.HexColor("#44403C"))
    c.drawString(
        42,
        y,
        f"Verified Skills: {len(report['verifications'])}   |   Avg Assessment: {report['avg_test_score']}%   |   Avg Practical Evaluation: {report['avg_practical_score']}%",
    )

    y -= 36
    c.setFillColor(colors.HexColor("#1C1917"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(42, y, "Verified Skills & Credentials")
    y -= 20
    c.setFont("Helvetica", 10.5)
    if report["verifications"]:
        for verif in report["verifications"][:10]:
            c.setFillColor(colors.HexColor("#1B4D3E"))
            c.drawString(48, y, f"• {verif.skill.name} ({verif.verification_level}) — {verif.score_achieved:.1f}%  [{verif.verification_code}]")
            y -= 18
    else:
        c.drawString(48, y, "No verified skills recorded yet.")
        y -= 18

    y -= 20
    c.setFillColor(colors.HexColor("#1C1917"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(42, y, "Recent Practical Evaluations")
    y -= 20
    c.setFont("Helvetica", 10.5)
    if report["evaluations"]:
        for ev in report["evaluations"][:8]:
            title = ev.submission.title if ev.submission else "Assessment Review"
            c.setFillColor(colors.HexColor("#44403C"))
            c.drawString(48, y, f"• {title} — {ev.percentage:.1f}% ({ev.decision.replace('_', ' ').title()})")
            y -= 18
    else:
        c.drawString(48, y, "No practical evaluations completed yet.")

    c.showPage()
    c.save()
    return pdf_path


def export_assessment_report_pdf(assessment_id: int) -> str:
    """Export cohort assessment performance report to PDF."""
    report = build_assessment_report(assessment_id)
    assessment = report["assessment"]
    export_dir = current_app.config["ASSESSMENT_REPORT_DIR"]
    os.makedirs(export_dir, exist_ok=True)
    pdf_path = os.path.join(export_dir, f"assessment_{assessment.id}_report.pdf")

    c, h = _create_report_canvas(
        pdf_path,
        "#C2593F",
        "SkillProof · Assessment Performance Report",
        f"Assessment: {assessment.title} · Skill: {assessment.skill.name}",
    )

    y = h - 125
    c.setFillColor(colors.HexColor("#1C1917"))
    c.setFont("Helvetica-Bold", 12)
    c.drawString(
        42,
        y,
        f"Completed Attempts: {report['completed_count']}   |   Average Score: {report['avg_score']}%   |   Pass Rate: {report['pass_rate']}%",
    )

    y -= 34
    c.drawString(42, y, "Candidate Attempts")
    y -= 20
    c.setFont("Helvetica", 10.5)
    for att in report["attempts"][:20]:
        c.setFillColor(colors.HexColor("#44403C"))
        status = "PASS" if att.passed else "FAIL"
        c.drawString(48, y, f"• {att.candidate.full_name} — {att.total_score}/{att.max_score} ({att.percentage}%) [{status}]")
        y -= 18
        if y < 60:
            break

    c.showPage()
    c.save()
    return pdf_path



def export_skill_analysis_csv(export_dir: str) -> str:
    """Export platform skill verification breakdown to a formula-safe CSV file."""
    os.makedirs(export_dir, exist_ok=True)
    csv_path = os.path.join(export_dir, "skill_analysis_summary.csv")
    rows = build_skill_analysis()
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["Skill", "Category", "Verified Candidates", "Average Score %"])
        for row in rows:
            cat_name = row["skill"].category.name if row["skill"].category else "General"
            writer.writerow(
                [
                    sanitize_csv_cell(row["skill"].name),
                    sanitize_csv_cell(cat_name),
                    row["verified_count"],
                    row["avg_score"],
                ]
            )
    return csv_path
