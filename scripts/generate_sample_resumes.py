"""
One-off script used to generate the sample_data/resumes/ folder for this repo.
Not part of the agent pipeline itself — just a content generator so reviewers
have a realistic, varied set of resumes to test against (some strong fits,
some weak fits, some in PDF/DOCX to prove multi-format parsing works).
"""

import os

from docx import Document
from fpdf import FPDF

RESUMES = {

"john_carter.txt": """John Carter
john.carter@email.com | (555) 123-4567

Summary
Backend engineer with 5 years of experience building Python web services.

Skills
Python, Django, FastAPI, PostgreSQL, SQL, Docker, Git, REST API, AWS, Redis

Experience
Senior Backend Engineer, Vantix Labs (2021 - present)
- Led migration of monolith to microservices using Docker and Kubernetes
- Designed REST APIs serving 2M+ requests/day
- Mentored 2 junior engineers

Backend Engineer, Datastream Inc (2019 - 2021)
- Built internal tooling in Python/Django backed by PostgreSQL
- Wrote CI/CD pipelines with Jenkins and Docker

Education
Bachelor of Technology in Computer Science, NIT Trichy (2019)
""",

"priya_menon.txt": """Priya Menon
priya.menon@email.com | +91 98765 43210

Summary
Full-stack developer with 4 years experience, recently focused on backend APIs.

Skills
Python, FastAPI, SQL, MySQL, Docker, Git, JavaScript, React

Experience
Software Engineer, Finlytics (2020 - present)
- Built FastAPI microservices for a fintech risk platform
- Wrote SQL queries and optimized MySQL database performance
- Collaborated with data team on ML pipeline integration

Junior Developer, Webnest (2019 - 2020)
- Built React frontend components
- Basic REST API work in Flask

Education
Bachelor of Engineering in Information Technology, VTU (2019)
""",

"david_okafor.txt": """David Okafor
david.okafor@email.com | (555) 987-6543

Summary
Junior developer, 1 year of experience, eager to grow into backend engineering.

Skills
Python, Flask, Git, HTML, CSS, JavaScript

Experience
Junior Software Developer, StartHub (2023 - present)
- Built small internal Flask apps
- Fixed bugs in a legacy PHP codebase
- Wrote unit tests

Education
Bachelor of Science in Computer Science, University of Lagos (2023)
""",

"aisha_rahman.txt": """Aisha Rahman
aisha.rahman@email.com | +91 99887 66554

Summary
Backend engineer with 6 years experience, strong in Python and cloud infrastructure.

Skills
Python, Django, PostgreSQL, SQL, Docker, Kubernetes, AWS, Redis, Git, System Design

Experience
Staff Software Engineer, Cloudbeacon (2022 - present)
- Owns core billing microservice, 99.99% uptime SLA
- Led system design reviews for new services
- Deployed services on AWS using Kubernetes and Terraform

Software Engineer II, PayNow (2018 - 2022)
- Built Django-based REST APIs for a payments platform
- Optimized PostgreSQL queries, reduced latency by 40%

Education
Master of Science in Computer Science, IIT Bombay (2018)
""",

"marcus_lee.txt": """Marcus Lee
marcus.lee@email.com | (555) 222-3344

Summary
Frontend-focused engineer exploring backend roles. 3 years experience.

Skills
JavaScript, TypeScript, React, Next.js, HTML, CSS, Node.js, Git

Experience
Frontend Engineer, Bright Retail (2021 - present)
- Built React/Next.js storefront used by 500k monthly users
- Some Node.js/Express API work for internal tools

Education
Bachelor of Arts in Computer Science, UC Davis (2021)
""",

"sophia_martinez.txt": """Sophia Martinez
sophia.martinez@email.com | (555) 444-5566

Summary
Backend engineer with 3 years of experience in Python and API development.

Skills
Python, FastAPI, Django, SQL, PostgreSQL, Docker, Git, REST API, Agile, Scrum

Experience
Software Engineer, Northline Health (2021 - present)
- Built FastAPI services for a healthcare scheduling platform
- Designed REST APIs used by 3 mobile apps
- Participated in Agile/Scrum ceremonies, worked closely with product team

Education
Bachelor of Science in Computer Science, Arizona State University (2021)
""",

"ravi_shankar.txt": """Ravi Shankar
ravi.shankar@email.com | +91 90000 11122

Summary
Data engineer with 4 years experience, some backend API exposure.

Skills
Python, SQL, Pandas, NumPy, ETL, Data Engineering, Docker, Git, AWS

Experience
Data Engineer, Marketpulse Analytics (2020 - present)
- Built ETL pipelines in Python processing 10M+ rows/day
- Wrote SQL-heavy reporting jobs on AWS Redshift
- Occasional Flask APIs for internal dashboards

Education
Bachelor of Technology in Computer Science, Anna University (2020)
""",

"emma_wilson.txt": """Emma Wilson
emma.wilson@email.com | (555) 777-8899

Summary
Recent graduate, internship experience in backend development.

Skills
Python, Flask, SQL, Git, HTML, CSS

Experience
Software Engineering Intern, GreenBridge (Summer 2023)
- Built small Flask API for internal tool
- Wrote SQL queries against a PostgreSQL database

Education
Bachelor of Science in Computer Science, University of Michigan (2024)
""",

"carlos_fernandez.txt": """Carlos Fernandez
carlos.fernandez@email.com | +34 611 222 333

Summary
Senior backend engineer, 8 years experience, deep expertise in Python and distributed systems.

Skills
Python, Django, FastAPI, PostgreSQL, SQL, Docker, Kubernetes, AWS, Redis,
System Design, Microservices, Git, Leadership, Mentoring

Experience
Principal Engineer, Orbital Systems (2020 - present)
- Architected microservices platform handling 50M+ daily events
- Led team of 6 engineers, mentored junior and mid-level staff
- Drove adoption of Kubernetes and Terraform across the org

Senior Software Engineer, Vector Analytics (2016 - 2020)
- Built Django/PostgreSQL backend for a B2B SaaS product
- Introduced Redis caching layer, cut API latency by 60%

Education
Master of Science in Computer Science, Universidad Politecnica de Madrid (2016)
""",

"nina_patel.txt": """Nina Patel
nina.patel@email.com | +91 98111 22233

Summary
Product manager with technical background, 5 years experience. Exploring engineering roles.

Skills
SQL, Communication, Leadership, Project Management, Stakeholder Management, Agile, Jira

Experience
Product Manager, Loopwave (2020 - present)
- Managed roadmap for a backend platform team
- Wrote SQL queries for product analytics
- Coordinated with engineering on API requirements

Education
Bachelor of Business Administration, Symbiosis (2019)
""",

"tom_baker.txt": """Tom Baker
tom.baker@email.com | (555) 333-2211

Summary
DevOps engineer with 5 years experience, strong infra background, some backend Python.

Skills
Python, Docker, Kubernetes, AWS, Terraform, CI/CD, Jenkins, Git, Linux, Bash, SQL

Experience
DevOps Engineer, Skyline Cloud (2019 - present)
- Manages Kubernetes clusters across 3 AWS regions
- Wrote Python automation scripts for infra provisioning
- Built CI/CD pipelines with Jenkins and Docker

Education
Bachelor of Science in Information Technology, Purdue University (2019)
""",

"grace_kim.txt": """Grace Kim
grace.kim@email.com | (555) 666-9900

Summary
Backend engineer with 2 years experience, quick learner, strong CS fundamentals.

Skills
Python, FastAPI, SQL, PostgreSQL, Git, REST API, Docker

Experience
Software Engineer, Nimbus Apps (2022 - present)
- Built FastAPI microservices for a scheduling product
- Wrote PostgreSQL migrations and queries
- Containerized services with Docker

Education
Bachelor of Science in Computer Science, Georgia Tech (2022)
""",
}

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "sample_data", "resumes")
os.makedirs(OUT_DIR, exist_ok=True)


def write_txt_files():
    for filename, content in RESUMES.items():
        path = os.path.join(OUT_DIR, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    print(f"Wrote {len(RESUMES)} .txt resumes to {OUT_DIR}")


def convert_to_docx(txt_filename, docx_filename):
    src = os.path.join(OUT_DIR, txt_filename)
    with open(src, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()
    for line in lines:
        doc.add_paragraph(line)
    dest = os.path.join(OUT_DIR, docx_filename)
    doc.save(dest)
    os.remove(src)
    print(f"Converted {txt_filename} -> {docx_filename}")


def convert_to_pdf(txt_filename, pdf_filename):
    src = os.path.join(OUT_DIR, txt_filename)
    with open(src, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    for line in lines:
        safe_line = line.encode("latin-1", "replace").decode("latin-1").strip()
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 6, safe_line if safe_line else " ")
    dest = os.path.join(OUT_DIR, pdf_filename)
    pdf.output(dest)
    os.remove(src)
    print(f"Converted {txt_filename} -> {pdf_filename}")


if __name__ == "__main__":
    write_txt_files()
    # Convert a few to PDF/DOCX to prove the parser handles all three formats.
    convert_to_docx("aisha_rahman.txt", "aisha_rahman.docx")
    convert_to_docx("carlos_fernandez.txt", "carlos_fernandez.docx")
    convert_to_pdf("john_carter.txt", "john_carter.pdf")
    convert_to_pdf("sophia_martinez.txt", "sophia_martinez.pdf")
