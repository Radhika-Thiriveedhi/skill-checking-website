"""Unit tests for CSV formula injection protection and skill export."""
import csv

from app.services.report_service import export_skill_analysis_csv
from app.utils.validators import sanitize_csv_cell


def test_sanitize_csv_cell_neutralizes_dangerous_prefixes():
    assert sanitize_csv_cell("=HYPERLINK('http://evil')").startswith("'=")
    assert sanitize_csv_cell("+SUM(1,2)") == "'+SUM(1,2)"
    assert sanitize_csv_cell("-10") == "'-10"
    assert sanitize_csv_cell("@cmd") == "'@cmd"
    assert sanitize_csv_cell("Clean Skill Name") == "Clean Skill Name"
    assert sanitize_csv_cell(None) == ""


def test_export_skill_analysis_csv_writes_sanitized_rows(app, tmp_path):
    with app.app_context():
        out_path = export_skill_analysis_csv(str(tmp_path))
        rows = list(csv.reader(open(out_path, encoding="utf-8")))
        assert rows[0] == ["Skill", "Category", "Verified Candidates", "Average Score %"]
        assert len(rows) >= 2



def test_sanitize_csv_cell_handles_tab_and_cr_prefixes():
    assert sanitize_csv_cell("\t=cmd") == "'\t=cmd"
    assert sanitize_csv_cell("\r+SUM(1,1)") == "'\r+SUM(1,1)"



def test_csv_export_neutralizes_injected_skill_formula_row(app, tmp_path):
    from extensions import db
    from app.models import Skill, SkillCategory

    with app.app_context():
        cat = SkillCategory.query.first()
        evil = Skill(name="=CMD('calc')", slug="cmd-calc-test", category_id=cat.id, is_active=True)
        db.session.add(evil)
        db.session.commit()
        out_path = export_skill_analysis_csv(str(tmp_path))
        content = open(out_path, encoding="utf-8").read()
        assert "'=CMD('calc')" in content
