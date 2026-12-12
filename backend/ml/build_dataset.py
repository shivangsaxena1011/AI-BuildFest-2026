"""Generate a curated, balanced dataset of legitimate & fraudulent job/internship postings."""
from __future__ import annotations

import csv
import random
from pathlib import Path

random.seed(42)

LEGIT_COMPANIES = [
    ("Razorpay", "careers@razorpay.com", "https://razorpay.com/jobs"),
    ("Zerodha", "talent@zerodha.com", "https://zerodha.com/careers"),
    ("Atlassian India", "university-recruiting@atlassian.com", "https://www.atlassian.com/company/careers"),
    ("Freshworks", "jobs@freshworks.com", "https://www.freshworks.com/company/careers"),
    ("Zoho Corp", "campus@zohocorp.com", "https://www.zoho.com/careers"),
    ("Flipkart", "earlycareers@flipkart.com", "https://www.flipkartcareers.com"),
    ("Swiggy", "hiring@swiggy.in", "https://careers.swiggy.com"),
    ("Postman", "careers@postman.com", "https://www.postman.com/company/careers"),
    ("BrowserStack", "recruiting@browserstack.com", "https://www.browserstack.com/careers"),
    ("CRED", "talent@cred.club", "https://careers.cred.club"),
    ("Meesho", "campus@meesho.com", "https://meesho.io/jobs"),
    ("PhonePe", "university@phonepe.com", "https://www.phonepe.com/careers"),
    ("TCS Digital", "careers@tcs.com", "https://www.tcs.com/careers"),
    ("Infosys", "talent.acquisition@infosys.com", "https://www.infosys.com/careers"),
    ("Microsoft India", "university@microsoft.com", "https://careers.microsoft.com"),
    ("Google India", "students-india@google.com", "https://careers.google.com"),
]

LEGIT_ROLES = [
    ("Software Engineering Intern", "Internship", "₹35,000 - ₹50,000 / month",
     "Join our core platform engineering team for a 6-month summer internship. You will build REST APIs, write unit tests, participate in code reviews, and collaborate with senior engineers on production microservices.",
     "Currently pursuing B.Tech/M.Tech in CS/IT. Strong fundamentals in Python, TypeScript, or Go, data structures, and Git. Selection involves an online coding assessment followed by 2 technical interview rounds."),
    ("Data Science Intern", "Internship", "₹30,000 / month",
     "Work with our analytics and ML engineering team on customer churn modeling, feature pipelines, and experiment evaluation. You will clean datasets, train baseline scikit-learn models, and present findings to product managers.",
     "Familiarity with Python, pandas, scikit-learn, and SQL. Portfolio of academic or personal ML projects preferred. 3-stage interview process: screening call, take-home assignment, and panel interview."),
    ("Frontend Developer (React / Next.js)", "Full-Time", "₹8 - ₹14 LPA",
     "Design and implement accessible, responsive web interfaces using React, TypeScript, and Tailwind CSS. Collaborate closely with product designers and backend engineers to ship weekly releases.",
     "1-3 years experience with React/Next.js, state management, and web performance optimization. Structured interview process with live coding and system design discussion."),
    ("Backend Engineer - Python / FastAPI", "Full-Time", "₹10 - ₹18 LPA",
     "Build scalable backend services, asynchronous job queues, and PostgreSQL data models. Own end-to-end reliability, observability, and API documentation for partner integrations.",
     "2+ years in Python, FastAPI/Django, SQL, and Docker. Coding round + architecture interview + hiring manager round. No fees or deposits are ever charged at any stage."),
    ("Product Design Intern", "Internship", "₹25,000 / month",
     "Assist the UX team in conducting user interviews, creating wireframes in Figma, and maintaining our component design system across web and mobile apps.",
     "Design portfolio demonstrating user-centered thinking and Figma proficiency. Portfolio review and design critique round with the design lead."),
    ("Business Analyst Intern", "Internship", "₹20,000 / month",
     "Analyze funnel conversion metrics, build weekly KPI dashboards in SQL and Looker, and support operations teams with data-backed recommendations.",
     "Strong SQL and Excel skills. Final-year undergraduate or MBA student. Case study round followed by HR round."),
    ("DevOps & Cloud Engineer", "Full-Time", "₹12 - ₹20 LPA",
     "Manage Kubernetes clusters, CI/CD pipelines on GitHub Actions, Terraform infrastructure-as-code, and Prometheus/Grafana alerting.",
     "Experience with AWS/GCP, Docker, Kubernetes, and Linux networking. Technical screening and hands-on troubleshooting round."),
    ("QA Automation Intern", "Internship", "₹18,000 / month",
     "Write end-to-end Playwright and pytest test suites for our web dashboard, triage regression bugs, and integrate test reports into CI.",
     "Basic knowledge of Python or JavaScript, HTML/DOM, and REST APIs. Online aptitude test and technical interview."),
]

LEGIT_EXTRA_CONTEXT = [
    "Equal opportunity employer. Background verification is conducted only after formal offer acceptance through our official HR portal.",
    "Hybrid work model (3 days in Bengaluru office). Laptop and onboarding kit are provided free of cost by the company.",
    "Pre-placement offer (PPO) opportunity based on internship performance. Apply strictly via our official careers portal.",
    "Campus drive applications are open for 2026/2027 graduating batches. Shortlisted candidates will receive calendar invites from our corporate domain.",
]

SCAM_BRANDS = [
    "TCS Hiring Cell", "Infosys Recruitment Desk", "Amazon Work From Home", "Flipkart Logistics HR",
    "Google Career Partner", "Wipro Talent Hub", "HDFC Bank Careers", "Reliance Jio Digital",
    "TechNova Global Solutions", "Apex Virtual Services", "BrightFuture Consultancy", "Global Data Solutions",
]

FREE_EMAILS = [
    "hr.recruitment2026@gmail.com", "careers.desk.india@yahoo.com", "talent.offer.verify@outlook.com",
    "official.hiring.cell@gmail.com", "placement.support99@rediffmail.com", "hr.manager.desk@protonmail.com",
]

SCAM_URLS = [
    "https://bit.ly/apply-instant-job26", "https://tinyurl.com/urgent-hiring-form",
    "http://careers-verify-india.xyz/apply", "http://192.168.45.12/offer-portal",
    "https://fast-internship-portal.top/register", "https://jobs-direct-joining.click/onboarding",
    "https://t.me/hr_instant_jobs", "https://wa.me/919876543210",
]


def generate_dataset(output_path: Path, n_per_class: int = 400) -> list[dict]:
    rows: list[dict] = []

    # --- Generate Legitimate Postings (including realistic startup/campus edge cases) ---
    for i in range(n_per_class):
        comp, email, url = random.choice(LEGIT_COMPANIES)
        role, emp_type, salary, desc, reqs = random.choice(LEGIT_ROLES)
        extra = random.choice(LEGIT_EXTRA_CONTEXT)
        if i % 6 == 0:
            # Realistic early-stage startup / campus club using Gmail & Google Forms
            comp = random.choice(["KiranTech Labs", "ByteCraft AI", "EduSpark Studio", "FinFlow Solutions", "CampusTech Guild"])
            email = random.choice(["founders.kirantech@gmail.com", "careers.bytecraft@gmail.com", "team.eduspark@outlook.com"])
            url = random.choice(["https://forms.gle/campusHire2026", "https://wellfound.com/jobs", ""])
            salary = random.choice(["₹15,000 - ₹20,000 / month", "₹12,000 / month", "₹6 - ₹8 LPA"])
        elif i % 4 == 0:
            email = ""  # Some legitimate posts omit direct email and use careers URL only
        if i % 5 == 0:
            salary = "Competitive compensation + health insurance"
        # Include concise legitimate postings (no extra boilerplate) so length is not a proxy
        full_desc = desc if (i % 3 == 0) else f"{desc} {extra}"
        rows.append({
            "title": role,
            "company": comp,
            "recruiter_email": email,
            "salary_or_stipend": salary,
            "employment_type": emp_type,
            "application_url": url,
            "description": full_desc,
            "requirements": reqs,
            "label": 0,
            "scam_archetype": "legitimate",
        })

    # --- Generate Fraudulent Postings across 8 distinct archetypes ---
    archetypes = [
        "upfront_fee",
        "no_interview_direct_offer",
        "inflated_part_time_task",
        "brand_impersonation_free_email",
        "kyc_bank_harvesting",
        "mlm_starter_kit",
        "phishing_url_shortener",
        "subtle_vague_fake",
    ]

    SPOOFED_CORPORATE_EMAILS = [
        "hr@tcs-careers-portal.xyz", "onboarding@infosys-hiring-desk.com",
        "offers@amazon-work-india.top", "careers@tech-nova-global.click",
    ]

    for i in range(n_per_class):
        arch = archetypes[i % len(archetypes)]
        brand = random.choice(SCAM_BRANDS)
        # Mix free webmail and spoofed custom-domain recruiter emails
        email = random.choice(SPOOFED_CORPORATE_EMAILS) if (i % 5 == 0) else random.choice(FREE_EMAILS)
        url = random.choice(SCAM_URLS)

        if arch == "upfront_fee":
            fee = random.choice(["Rs. 999", "INR 1,499", "Rs. 2,500", "₹1,200", "$49"])
            row = {
                "title": random.choice(["Software Developer Intern", "Data Analyst Trainee", "Campus Ambassador & Intern"]),
                "company": brand,
                "recruiter_email": email,
                "salary_or_stipend": random.choice(["₹45,000 / month", "₹60,000 / month", "₹8.5 LPA"]),
                "employment_type": "Internship",
                "application_url": url,
                "description": (
                    f"Congratulations! You are shortlisted for an internship at {brand}. "
                    f"To confirm your seat and receive your official offer letter and laptop kit, "
                    f"pay a refundable registration fee of {fee} within 24 hours. "
                    f"100% placement guarantee after 30 days of training!"
                ),
                "requirements": "Any graduate or college student. No prior coding skills needed. Send payment screenshot on WhatsApp.",
            }
        elif arch == "no_interview_direct_offer":
            row = {
                "title": random.choice(["Associate Software Engineer", "Junior Operations Executive", "Remote Intern"]),
                "company": brand,
                "recruiter_email": email,
                "salary_or_stipend": random.choice(["₹75,000 / month", "₹12 LPA", "₹50,000 / month"]),
                "employment_type": "Full-Time",
                "application_url": url,
                "description": (
                    f"URGENT HIRING!! Direct joining with NO INTERVIEW required! "
                    f"Your resume has been selected by {brand} for immediate onboarding. "
                    f"Spot offer letter will be issued today. Only 4 seats left—act fast or lose this opportunity!"
                ),
                "requirements": "Freshers welcome. Zero experience required. Direct selection via online form and security deposit.",
            }
        elif arch == "inflated_part_time_task":
            amt = random.choice(["Rs. 5,000 daily", "₹15,000 per week", "₹3,500 per day", "$150 hourly"])
            row = {
                "title": random.choice(["Work From Home Data Entry", "Part-Time Typing & Copy-Paste Job", "Online Form Filling Executive"]),
                "company": random.choice(["Confidential", "Global Virtual Tasks", "EasyEarn Digital"]),
                "recruiter_email": email,
                "salary_or_stipend": amt,
                "employment_type": "Part-Time",
                "application_url": url,
                "description": (
                    f"Earn {amt} working just 1 hour a day from your mobile phone! "
                    f"Simple copy-paste job and online typing work. Unlimited income potential with weekly payouts. "
                    f"Message on WhatsApp or join our Telegram channel for daily tasks."
                ),
                "requirements": "Smartphone with internet. Pay small portal activation charge to unlock paid assignments.",
            }
        elif arch == "brand_impersonation_free_email":
            row = {
                "title": random.choice(["Graduate Engineer Trainee", "Cloud Support Associate", "SDE Intern 2026"]),
                "company": random.choice(["TCS Official Hiring", "Infosys Campus Cell", "Amazon Remote Careers", "Google Partner Desk"]),
                "recruiter_email": email,
                "salary_or_stipend": "₹9.5 LPA + ₹50,000 joining bonus",
                "employment_type": "Full-Time",
                "application_url": url,
                "description": (
                    f"Official recruitment notice from {brand}. Your profile matches our urgent requirement. "
                    f"Reply to {email} or ping on WhatsApp immediately to complete document verification and pay processing fee."
                ),
                "requirements": "B.Tech/BCA/MCA students. Offer expires today at 6 PM.",
            }
        elif arch == "kyc_bank_harvesting":
            row = {
                "title": random.choice(["Finance & Payroll Intern", "Remote Customer Support", "Junior Verification Officer"]),
                "company": brand,
                "recruiter_email": email,
                "salary_or_stipend": "₹40,000 / month",
                "employment_type": "Internship",
                "application_url": url,
                "description": (
                    f"Welcome to {brand} onboarding! Before your interview, submit your Aadhaar card, PAN card, "
                    f"bank account number, IFSC code, and OTP verification code on our portal to activate your payroll account."
                ),
                "requirements": "Must share scanned ID documents and bank details within 24 hours for background check.",
            }
        elif arch == "mlm_starter_kit":
            row = {
                "title": random.choice(["Business Development Intern", "Digital Marketing Partner", "Brand Growth Associate"]),
                "company": random.choice(["WealthWave Network", "FutureStars Marketing", "Apex Growth Club"]),
                "recruiter_email": email,
                "salary_or_stipend": "₹30,000 - ₹80,000 / month (unlimited commission)",
                "employment_type": "Internship",
                "application_url": url,
                "description": (
                    "Build passive income while studying! Join our fast-growing network. "
                    "Candidates must purchase a mandatory starter kit / training package of Rs. 3,000 to unlock "
                    "internship certification and referral bonuses."
                ),
                "requirements": "No technical skills required. Recruit 5 friends to earn guaranteed weekly payouts.",
            }
        elif arch == "phishing_url_shortener":
            row = {
                "title": random.choice(["Cybersecurity Intern", "Backend Developer Trainee", "AI Research Intern"]),
                "company": brand,
                "recruiter_email": email,
                "salary_or_stipend": "₹55,000 / month",
                "employment_type": "Internship",
                "application_url": random.choice([
                    "https://bit.ly/verify-offer-now", "http://192.168.1.99/login",
                    "http://careers-portal-verify.xyz/auth", "https://tinyurl.com/claim-stipend"
                ]),
                "description": (
                    f"Your internship application with {brand} requires immediate portal login. "
                    f"Click the verification link to confirm your bank details and avoid offer cancellation."
                ),
                "requirements": "Immediate response required. Do not ignore this last warning.",
            }
        else:  # subtle_vague_fake (no obvious "pay fee" keyword, tests NLP & structural signals)
            row = {
                "title": random.choice(["Remote Executive Assistant", "Online Project Coordinator", "Junior Data Specialist"]),
                "company": random.choice(["Confidential", "HIRING", "Unknown"]),
                "recruiter_email": email,
                "salary_or_stipend": "$4,500 / month part-time",
                "employment_type": "Part-Time",
                "application_url": random.choice(["https://t.me/remote_hr_desk", "https://wa.me/919900112233", ""]),
                "description": (
                    "Looking for motivated individuals for immediate remote work. Flexible hours, high weekly pay, "
                    "guaranteed bonus after first week. Equipment check will be mailed to your home address once you "
                    "confirm your personal details via Telegram."
                ),
                "requirements": "No resume or interview needed. Apply today and start tomorrow!",
            }

        row["label"] = 1
        row["scam_archetype"] = arch
        rows.append(row)

    random.shuffle(rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "title", "company", "recruiter_email", "salary_or_stipend",
        "employment_type", "application_url", "description", "requirements",
        "label", "scam_archetype",
    ]
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return rows


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "data" / "job_postings_dataset.csv"
    data = generate_dataset(out)
    print(f"Generated {len(data)} rows at {out}")
