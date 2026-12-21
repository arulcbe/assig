from fpdf import FPDF


def create_pdf(filename, title, sections):
  pdf = FPDF()
  pdf.set_auto_page_break(auto=True, margin=15)
  pdf.set_font("Helvetica", size=12)

  for i, (heading, body) in enumerate(sections, start=1):
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"{title} - {heading}", ln=True)
    pdf.ln(5)
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 8, body)

  pdf.output(filename)
  print(f"Created {filename}")


# PDF 1: Company Policy (2024)
create_pdf(
    "hr_policy_2024.pdf",
    "HR Policy 2024",
    [
        (
            "Remote Work",
            (
                "Employees are allowed to work remotely up to 2 days per week"
                " with manager approval. Core hours are 10:00 AM to 4:00 PM."
            ),
        ),
        (
            "Leave & Expenses",
            (
                "Full-time employees receive 18 days of paid annual leave per"
                " year. Travel meals are reimbursed up to $50 per day."
            ),
        ),
    ],
)

# PDF 2: Company Policy (2025 Update) - Intentionally disagrees on remote work & meals
create_pdf(
    "hr_policy_2025_update.pdf",
    "HR Policy 2025",
    [
        (
            "Remote Work Update",
            (
                "Starting January 2025, employees may work remotely up to 4"
                " days per week. Core collaboration hours remain 10:00 AM to"
                " 4:00 PM."
            ),
        ),
        (
            "Expense Update",
            (
                "Daily meal reimbursement during business travel has been"
                " increased to $75 per day. Annual leave policy remains"
                " unchanged."
            ),
        ),
    ],
)

# PDF 3: Engineering Handbook - Unrelated overlapping doc
create_pdf(
    "engineering_handbook.pdf",
    "Eng Handbook",
    [
        (
            "Onboarding & Tools",
            (
                "New engineers receive a MacBook Pro and access to GitHub and"
                " Jira. Production deployments require at least two peer code"
                " reviews."
            ),
        ),
        (
            "On-Call Policy",
            (
                "Engineers join the on-call rotation after 3 months. On-call"
                " shifts last one week and include a $250 weekly stipend."
            ),
        ),
    ],
)
