"""Read a recruiter .xlsx: locate the header row, parse + validate + dedupe."""
import re
import openpyxl

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_COMPANY_KEYS = ("company",)
_NAME_KEYS = ("name", "recruiter", "hr")
_EMAIL_KEYS = ("email", "mail")


def _norm(s) -> str:
    return str(s).strip().lower() if s is not None else ""


def _find_header(rows) -> int:
    """Return the index of the row that has company + email-ish headers."""
    for i, row in enumerate(rows):
        cells = [_norm(c) for c in row]
        has_company = any(any(k in c for k in _COMPANY_KEYS) for c in cells)
        has_email = any(any(k in c for k in _EMAIL_KEYS) for c in cells)
        if has_company and has_email:
            return i
    raise ValueError("Could not find a header row with Company + Email columns")


def _col(headers, keys, exclude=()) -> int:
    for i, h in enumerate(headers):
        if i in exclude:
            continue
        if any(k in _norm(h) for k in keys):
            return i
    return -1


def filter_by_company(rows, name) -> list:
    """Return contacts whose company contains `name` (case-insensitive)."""
    n = str(name).strip().lower()
    return [r for r in rows if n in r["company"].lower()]


def load_contacts(path) -> list:
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    h = _find_header(rows)
    headers = rows[h]
    # Find company + email first; detect the name column among the OTHERS so that
    # "Company Name" (which contains "name") isn't mistaken for the name column.
    ci = _col(headers, _COMPANY_KEYS)
    ei = _col(headers, _EMAIL_KEYS, exclude={ci})
    ni = _col(headers, _NAME_KEYS, exclude={ci, ei})
    out, seen = [], set()
    for row in rows[h + 1:]:
        if ci >= len(row) or ei >= len(row):
            continue
        company = str(row[ci]).strip() if row[ci] else ""
        email = str(row[ei]).strip() if row[ei] else ""
        name = str(row[ni]).strip() if 0 <= ni < len(row) and row[ni] else ""
        if not company or not EMAIL_RE.match(email):
            continue
        if email.lower() in seen:
            continue
        seen.add(email.lower())
        out.append({"company": company, "hr_name": name, "email": email})
    return out
