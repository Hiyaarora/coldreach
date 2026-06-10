import openpyxl
from coldreach import contacts


def _make_xlsx(path):
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["Recruiter Email Database"])           # title
    ws.append(["All verified"])                        # title
    ws.append([])                                      # blank
    ws.append(["Company Name", "HR / Recruiter Name", "Designation", "Email ID"])
    ws.append(["Honeywell", "Gazala Sultana", "TA Lead", "gazala@in.honeywell.com"])
    ws.append(["", "", "", ""])                        # blank row (skip)
    ws.append(["PwC", "Asha", "CHRO", "not-an-email"])  # invalid email (skip)
    ws.append(["GitLab", "Sam", "Recruiter", "sam@gitlab.com"])
    wb.save(path)


def test_load_contacts_parses_valid_rows(tmp_path):
    p = tmp_path / "hr.xlsx"; _make_xlsx(p)
    rows = contacts.load_contacts(p)
    assert [c["company"] for c in rows] == ["Honeywell", "GitLab"]
    assert rows[0]["hr_name"] == "Gazala Sultana"
    assert rows[0]["email"] == "gazala@in.honeywell.com"


def test_filter_by_company():
    rows = [{"company": "Honeywell", "hr_name": "G", "email": "g@h.com"},
            {"company": "Dassault Systèmes", "hr_name": "P", "email": "p@d.com"},
            {"company": "PwC", "hr_name": "A", "email": "a@p.com"}]
    assert [c["email"] for c in contacts.filter_by_company(rows, "dassault")] == ["p@d.com"]
    assert [c["email"] for c in contacts.filter_by_company(rows, "HONEY")] == ["g@h.com"]
    assert contacts.filter_by_company(rows, "google") == []


def test_dedupe_by_email(tmp_path):
    p = tmp_path / "hr.xlsx"
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["Company Name", "HR / Recruiter Name", "Designation", "Email ID"])
    ws.append(["A", "X", "HR", "dup@a.com"])
    ws.append(["A2", "Y", "HR", "dup@a.com"])
    wb.save(p)
    assert len(contacts.load_contacts(p)) == 1
