"""
Generate a SYNTHETIC hospital dataset for practice.

Every patient, provider and facility here is fictional. The numbers follow
realistic patterns (payer mix, length of stay, denial rates) but describe no
real organization.

The data deliberately includes the kinds of problems real source data has:
missing values, inconsistent labels, duplicate records, impossible timestamps
and encounters that were never billed. Finding and handling them is part of
the project.

Usage:  python generate_data.py
Writes: ../data/*.csv
"""

import csv
import os
import random
from datetime import date, datetime, timedelta

random.seed(2027)  # same data every run

OUT = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(OUT, exist_ok=True)

DATA_START = datetime(2025, 1, 1)
DATA_END = datetime(2026, 11, 30, 23, 59)

N_PATIENTS = 3000
N_PROVIDERS = 60

# ---------------------------------------------------------------- facilities
facilities = [
    (1, "Lakeside Regional Medical Center", "Dallas", "TX", 420),
    (2, "Cedar Hills General Hospital", "Fort Worth", "TX", 310),
    (3, "Brazos Valley Medical Center", "Waco", "TX", 180),
    (4, "Gulf Coast Community Hospital", "Houston", "TX", 360),
    (5, "Hill Country Regional Hospital", "San Antonio", "TX", 250),
    (6, "Red River Medical Center", "Plano", "TX", 140),
]
facility_weights = [0.26, 0.20, 0.09, 0.22, 0.15, 0.08]

# ----------------------------------------------------------------- providers
FIRST = ["James", "Maria", "Robert", "Linda", "Michael", "Patricia", "David", "Jennifer",
         "Carlos", "Aisha", "Wei", "Priya", "Daniel", "Sofia", "Andre", "Grace", "Omar",
         "Elena", "Marcus", "Hannah", "Luis", "Fatima", "Kevin", "Nicole", "Samuel",
         "Rachel", "Diego", "Mei", "Tyler", "Amara", "Jordan", "Leah", "Victor", "Chloe",
         "Isaac", "Nadia", "Ethan", "Yara", "Noah", "Ava", "Mateo", "Zoe", "Liam", "Ruth"]
LAST = ["Johnson", "Garcia", "Nguyen", "Patel", "Smith", "Rodriguez", "Kim", "Okafor",
        "Brown", "Martinez", "Chen", "Hernandez", "Davis", "Lopez", "Wilson", "Ali",
        "Anderson", "Gonzalez", "Thomas", "Moore", "Jackson", "Lee", "Perez", "White",
        "Harris", "Clark", "Lewis", "Robinson", "Walker", "Young", "Allen", "King",
        "Wright", "Scott", "Torres", "Hill", "Flores", "Green", "Adams", "Baker", "Rivera"]

DEPARTMENTS = {
    "Emergency Medicine": 0.20,
    "Internal Medicine": 0.20,
    "Cardiology": 0.14,
    "Orthopedics": 0.12,
    "General Surgery": 0.10,
    "Pulmonology": 0.08,
    "Family Medicine": 0.16,
}

providers = []
for pid in range(1, N_PROVIDERS + 1):
    dept = random.choices(list(DEPARTMENTS), weights=list(DEPARTMENTS.values()))[0]
    fac = random.choices([f[0] for f in facilities], weights=facility_weights)[0]
    name = f"Dr. {random.choice(FIRST)} {random.choice(LAST)}"
    hire = date(2008, 1, 1) + timedelta(days=random.randint(0, 6200))
    providers.append([pid, name, dept, fac, hire.isoformat()])

def providers_for(depts, facility=None):
    pool = [p for p in providers if p[2] in depts and (facility is None or p[3] == facility)]
    return pool or [p for p in providers if p[2] in depts]

# ------------------------------------------------------------------ patients
INSURANCE = {"Commercial": 0.42, "Medicare": 0.27, "Medicaid": 0.21, None: 0.10}
ZIPS = ["75201", "75204", "75219", "76102", "76107", "76706", "77002", "77030",
        "78205", "78229", "75023", "75093", "75061", "76010", "77450", "78572"]

patients = []
chronic = set()
for i in range(N_PATIENTS):
    pid = 100001 + i
    dob = date(1938, 1, 1) + timedelta(days=random.randint(0, 25500))
    age = (date(2026, 11, 30) - dob).days // 365
    ins = random.choices(list(INSURANCE), weights=list(INSURANCE.values()))[0]
    if age >= 65 and random.random() < 0.75:
        ins = "Medicare"
    gender = random.choices(["Female", "Male", None], weights=[0.52, 0.47, 0.01])[0]
    patients.append([pid, random.choice(FIRST), random.choice(LAST), dob.isoformat(),
                     gender, ins, random.choice(ZIPS)])
    if random.random() < (0.30 if age >= 60 else 0.10):
        chronic.add(pid)

patient_by_id = {p[0]: p for p in patients}

# ---------------------------------------------------------------- diagnoses
DX = {
    "Outpatient": [("I10", "Essential hypertension"), ("E11.9", "Type 2 diabetes without complications"),
                   ("J06.9", "Acute upper respiratory infection"), ("M54.5", "Low back pain"),
                   ("E78.5", "Hyperlipidemia, unspecified"), ("Z00.00", "General adult medical exam"),
                   ("F41.1", "Generalized anxiety disorder"), ("K21.9", "Gastro-esophageal reflux disease")],
    "Emergency": [("R07.9", "Chest pain, unspecified"), ("S93.40", "Sprain of ankle"),
                  ("R10.9", "Abdominal pain, unspecified"), ("J45.901", "Asthma with acute exacerbation"),
                  ("S52.501", "Fracture of right radius"), ("R51.9", "Headache, unspecified"),
                  ("N39.0", "Urinary tract infection")],
    "Inpatient": [("I21.9", "Acute myocardial infarction"), ("I50.9", "Heart failure, unspecified"),
                  ("J18.9", "Pneumonia, unspecified organism"), ("J44.1", "COPD with acute exacerbation"),
                  ("A41.9", "Sepsis, unspecified organism"), ("M17.11", "Primary osteoarthritis, right knee"),
                  ("K35.80", "Acute appendicitis"), ("I63.9", "Cerebral infarction, unspecified")],
}
COMORBID = [("E11.9", "Type 2 diabetes without complications"), ("I10", "Essential hypertension"),
            ("E78.5", "Hyperlipidemia, unspecified"), ("N18.3", "Chronic kidney disease, stage 3"),
            ("E66.9", "Obesity, unspecified")]

INPATIENT_DEPTS = {"I21.9": ["Cardiology"], "I50.9": ["Cardiology", "Internal Medicine"],
                   "J18.9": ["Pulmonology", "Internal Medicine"], "J44.1": ["Pulmonology"],
                   "A41.9": ["Internal Medicine"], "M17.11": ["Orthopedics"],
                   "K35.80": ["General Surgery"], "I63.9": ["Internal Medicine"]}

# ---------------------------------------------------------------- encounters
def rand_time(start, end):
    span = (end - start).total_seconds()
    return start + timedelta(seconds=random.randint(0, int(span)))

raw_encounters = []  # (patient_id, type, admit, discharge, provider_id, facility_id, charge, dx_list)

def make_encounter(pid, etype, admit, home_fac):
    if etype == "Inpatient":
        dx = random.choice(DX["Inpatient"])
        depts = INPATIENT_DEPTS[dx[0]]
        los_days = max(1, int(random.gammavariate(2.0, 2.2)))
        discharge = admit + timedelta(days=los_days, hours=random.randint(-6, 8))
        base = random.uniform(2800, 5200)
        charge = los_days * base + (random.uniform(9000, 26000) if depts[0] in ("Orthopedics", "General Surgery") else 0)
    elif etype == "Emergency":
        dx = random.choice(DX["Emergency"])
        depts = ["Emergency Medicine"]
        discharge = admit + timedelta(minutes=random.randint(90, 600))
        charge = random.uniform(750, 6500)
    else:
        dx = random.choice(DX["Outpatient"])
        depts = ["Family Medicine", "Internal Medicine", "Cardiology", "Orthopedics", "Pulmonology"]
        discharge = admit + timedelta(minutes=random.randint(20, 120))
        charge = random.uniform(140, 1300)
    prov = random.choice(providers_for(depts, home_fac))
    dxs = [dx]
    extra = random.random()
    if extra < (0.55 if etype == "Inpatient" else 0.18):
        dxs.append(random.choice([c for c in COMORBID if c[0] != dx[0]]))
    if etype == "Inpatient" and extra < 0.25:
        dxs.append(random.choice([c for c in COMORBID if c[0] not in (d[0] for d in dxs)]))
    return [pid, etype, admit, discharge, prov[0], prov[3], round(charge, 2), dxs]

for p in patients:
    pid = p[0]
    home_fac = random.choices([f[0] for f in facilities], weights=facility_weights)[0]
    is_chronic = pid in chronic
    n = max(1, int(random.gammavariate(2.0, 1.1 if not is_chronic else 2.2)))
    for _ in range(n):
        w = [0.30, 0.28, 0.42] if is_chronic else [0.07, 0.25, 0.68]
        etype = random.choices(["Inpatient", "Emergency", "Outpatient"], weights=w)[0]
        admit = rand_time(DATA_START, DATA_END - timedelta(hours=2))
        enc = make_encounter(pid, etype, admit, home_fac)
        raw_encounters.append(enc)
        # 30-day readmissions for chronic patients
        if etype == "Inpatient" and is_chronic and random.random() < 0.28:
            readmit = enc[3] + timedelta(days=random.randint(2, 29), hours=random.randint(0, 20))
            if readmit < DATA_END:
                raw_encounters.append(make_encounter(pid, "Inpatient", readmit, home_fac))

# keep only encounters that start inside the data window
raw_encounters = [e for e in raw_encounters if e[2] <= DATA_END]
raw_encounters.sort(key=lambda e: e[2])

encounters, diagnoses = [], []
dx_id = 1
for i, e in enumerate(raw_encounters):
    eid = 500001 + i
    pid, etype, admit, discharge, prov, fac, charge, dxs = e
    # still admitted: inpatient stays whose discharge would fall after the data end
    if discharge > DATA_END:
        discharge = None
    encounters.append([eid, pid, prov, fac, etype, admit, discharge, charge])
    for k, (code, desc) in enumerate(dxs):
        diagnoses.append([dx_id, eid, code, desc, k == 0])
        dx_id += 1

# data-quality issue: a handful of impossible timestamps (discharge before admit)
for e in random.sample([e for e in encounters if e[6] is not None], 7):
    e[6] = e[5] - timedelta(hours=random.randint(1, 30))

# ------------------------------------------------------------ billing claims
PAYER_RATE = {"Medicare": (0.32, 0.48), "Medicaid": (0.24, 0.38), "Commercial": (0.52, 0.82), "Self-Pay": (0.04, 0.28)}
DENIAL_REASONS = {"Prior authorization missing": 0.30, "Coding error": 0.22, "Not medically necessary": 0.18,
                  "Eligibility not verified": 0.17, "Timely filing limit exceeded": 0.13}
DENIAL_RATE = {"Medicare": 0.07, "Medicaid": 0.14, "Commercial": 0.10, "Self-Pay": 0.03}
MESSY = {"Medicare": ["medicare", "MEDICARE", "Medicare "], "Medicaid": ["medicaid", "Medicaid "],
         "Commercial": ["commercial", "Commercial "], "Self-Pay": ["Self Pay", "self-pay"]}

claims = []
cid = 900001
for e in encounters:
    eid, pid, _, _, _, admit, discharge, charge = e
    if discharge is None:
        continue                      # still admitted: not billed yet (expected)
    if random.random() < 0.025:
        continue                      # data-quality issue: discharged but never billed
    ins = patient_by_id[pid][5]
    payer = ins if ins else "Self-Pay"
    base_date = max(discharge, admit)
    submitted = base_date + timedelta(days=random.randint(1, 9))
    if submitted > DATA_END:
        submitted = DATA_END - timedelta(days=random.randint(0, 2))
    age_days = (DATA_END - submitted).days
    r = random.random()
    if age_days < 30:
        status = "Pending" if r < 0.62 else ("Denied" if r < 0.62 + DENIAL_RATE[payer] else "Paid")
    else:
        d = DENIAL_RATE[payer]
        status = "Denied" if r < d else ("Pending" if r < d + 0.05 else "Paid")
    paid_date, amount_paid, reason = None, None, None
    if status == "Paid":
        paid_dt = submitted + timedelta(days=random.randint(12, 58))
        if paid_dt > DATA_END:
            status = "Pending"
        else:
            lo, hi = PAYER_RATE[payer]
            paid_date = paid_dt.date().isoformat()
            amount_paid = round(charge * random.uniform(lo, hi), 2)
    if status == "Denied":
        reason = random.choices(list(DENIAL_REASONS), weights=list(DENIAL_REASONS.values()))[0]
    label = payer
    if random.random() < 0.02:        # data-quality issue: inconsistent payer labels
        label = random.choice(MESSY[payer])
    claims.append([cid, eid, label, status, submitted.date().isoformat(), paid_date, charge, amount_paid, reason])
    cid += 1

# data-quality issue: duplicate claims (same encounter billed twice)
for c in random.sample(claims, 45):
    dup = list(c)
    dup[0] = cid
    cid += 1
    claims.append(dup)
claims.sort(key=lambda c: (c[4], c[0]))

# ------------------------------------------------------------------- write
def fmt(v):
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, bool):
        return "true" if v else "false"
    return v

def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([fmt(v) for v in r])
    print(f"{name:<22} {len(rows):>7,} rows")

write("facilities.csv", ["facility_id", "facility_name", "city", "state", "bed_count"], facilities)
write("providers.csv", ["provider_id", "provider_name", "department", "facility_id", "hire_date"], providers)
write("patients.csv", ["patient_id", "first_name", "last_name", "date_of_birth", "gender", "insurance_type", "zip_code"], patients)
write("encounters.csv", ["encounter_id", "patient_id", "provider_id", "facility_id", "encounter_type",
                         "admit_timestamp", "discharge_timestamp", "total_charge"], encounters)
write("diagnoses.csv", ["diagnosis_id", "encounter_id", "icd10_code", "diagnosis_description", "is_primary"], diagnoses)
write("billing_claims.csv", ["claim_id", "encounter_id", "payer", "claim_status", "submitted_date", "paid_date",
                             "amount_billed", "amount_paid", "denial_reason"], claims)
