# backend/app/seed.py
import random
from datetime import datetime, timedelta, date

from faker import Faker

from .core.database import Base, engine, SessionLocal
from . import models




fake = Faker()


def create_schema():
    Base.metadata.create_all(bind=engine)


def seed_studies_and_sites(db, n_studies=3, sites_per_study=5):
    studies = []
    sites = []

    phases = ["Phase II", "Phase III", "Phase IV"]
    ta_list = ["Oncology", "Cardiology", "Endocrinology", "Neurology"]

    for i in range(n_studies):
        study = models.Study(
            code=f"STUDY-{100+i}",
            name=fake.catch_phrase(),
            phase=random.choice(phases),
            therapeutic_area=random.choice(ta_list),
            status=random.choice(["Ongoing", "Completed", "Start-up"]),
            start_date=date.today() - timedelta(days=random.randint(100, 800)),
            end_date=None,
        )
        db.add(study)
        studies.append(study)

    db.commit()
    db.refresh(studies[0])  # just to ensure IDs are loaded

    for study in studies:
        for j in range(sites_per_study):
            site = models.Site(
                study_id=study.id,
                site_code=f"SITE-{study.id}-{j+1}",
                country=fake.country(),
                city=fake.city(),
                principal_investigator=fake.name(),
                status=random.choice(["Active", "On Hold"]),
            )
            db.add(site)
            sites.append(site)

    db.commit()
    return studies, sites


def seed_edc_lab_metrics_logs(db, sites, days_back=60):
    visit_names = ["Screening", "Baseline", "Week 4", "Week 8", "Week 12"]
    form_names = ["Vitals", "Concomitant Medications", "Adverse Events"]
    field_names = ["Systolic BP", "Diastolic BP", "Pulse", "Weight"]

    lab_tests = [
        ("Hemoglobin", 12.0, 16.0, "g/dL"),
        ("Creatinine", 0.6, 1.2, "mg/dL"),
        ("AST", 10, 40, "U/L"),
        ("ALT", 10, 40, "U/L"),
    ]

    today = datetime.utcnow().date()

    for site in sites:
        # Simulate ~30 subjects per site
        subject_ids = [f"{site.site_code}-SUBJ-{i+1}" for i in range(30)]

        # For each subject, create some EDC records and labs
        for subj in subject_ids:
            n_visits = random.randint(2, len(visit_names))
            for v in range(n_visits):
                visit_name = visit_names[v]

                # EDC records
                for form in form_names:
                    for field in field_names:
                        created_at = datetime.utcnow() - timedelta(days=random.randint(0, days_back))
                        edc = models.EDCRecord(
                            site_id=site.id,
                            subject_id=subj,
                            visit_name=visit_name,
                            form_name=form,
                            field_name=field,
                            field_value=str(random.randint(80, 180)),
                            is_query_open=random.choice([0, 0, 0, 1]),  # mostly 0
                            created_at=created_at,
                            updated_at=created_at,
                        )
                        db.add(edc)

                # Lab reports
                for test_name, low, high, unit in lab_tests:
                    normal = random.random() < 0.8
                    if normal:
                        value = random.uniform(low, high)
                        flag = "Normal"
                    else:
                        if random.random() < 0.5:
                            value = random.uniform(low * 0.5, low * 0.9)
                            flag = "Low"
                        else:
                            value = random.uniform(high * 1.1, high * 1.5)
                            flag = "High"

                    sample_time = datetime.utcnow() - timedelta(days=random.randint(0, days_back))
                    lab = models.LabReport(
                        site_id=site.id,
                        subject_id=subj,
                        sample_collected_at=sample_time,
                        test_name=test_name,
                        value=round(value, 2),
                        unit=unit,
                        normal_low=low,
                        normal_high=high,
                        flag=flag,
                        source_system=random.choice(["Central Lab", "Local Lab"]),
                    )
                    db.add(lab)

        # Site-level metrics per day
        for d in range(days_back):
            day = today - timedelta(days=d)
            metrics = {
                "Open Queries": random.randint(0, 50),
                "Resolved Queries": random.randint(0, 40),
                "Total Subjects Enrolled": random.randint(0, 40),
            }
            for name, value in metrics.items():
                metric = models.SiteMetric(
                    site_id=site.id,
                    metric_date=day,
                    metric_name=name,
                    metric_value=float(value),
                )
                db.add(metric)

        # Monitoring logs
        for _ in range(random.randint(3, 8)):
            visit_date = today - timedelta(days=random.randint(0, days_back))
            log = models.MonitoringLog(
                site_id=site.id,
                cra_name=fake.name(),
                visit_type=random.choice(["On-site", "Remote"]),
                visit_date=visit_date,
                key_findings=fake.paragraph(nb_sentences=3),
                action_items=fake.paragraph(nb_sentences=2),
                status=random.choice(["Open", "Closed", "In Progress"]),
            )
            db.add(log)

    db.commit()


def main():
    create_schema()
    db = SessionLocal()
    try:
        studies, sites = seed_studies_and_sites(db)
        seed_edc_lab_metrics_logs(db, sites)
        print("✅ Database schema created and synthetic data inserted.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
