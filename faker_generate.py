import csv
import os
import requests
import time
import datetime
import psutil
from faker import Faker

fake = Faker()

# YOUR LOCAL FASTAPI URL
RENDER_URL = "http://127.0.0.1:8000/generate-apta-certificate-pdf/"

# Output folders
pdf_dir = "generated_pdfs"
csv_dir = "generated_csv"

os.makedirs(pdf_dir, exist_ok=True)
os.makedirs(csv_dir, exist_ok=True)

parameters = [
    "Reliability", "Scalability", "Robustness/Resilience", "Latency", "Throughput",
    "Security", "Usability/User-Friendliness", "Maintainability", "Availability", "Cost",
    "Flexibility", "Portability", "Interoperability", "Resource Utilization", "Documentation Quality"
]


def rating_block():
    score = fake.random_int(min=3, max=5)
    remarks = {
        5: "Excellent performance.",
        4: "Good performance.",
        3: "Acceptable, needs improvement."
    }
    return score, remarks[score]


for i in range(1, 51):

    start = time.time()

    data = {
        "reference_no": f"APTA-{fake.random_number(digits=4)}",
        "consigned_from": fake.company() + "\n" + fake.address(),
        "consigned_to": fake.company() + "\n" + fake.address(),
        "transport_route": "Sea route via " + fake.city(),
        "official_use": "Verified",
        "tariff_item_number": str(fake.random_number(digits=4)),
        "package_marks_numbers": "PKG-" + str(fake.random_number(digits=3)),
        "package_description": fake.text(max_nb_chars=40),
        "origin_criterion": "Rule A",
        "gross_weight_or_quantity": f"{fake.random_int(min=100, max=2000)} KG",
        "invoice_number_date": f"INV-{fake.random_number(digits=5)}\nDate: {fake.date()}",
        "declaration_country": "India",
        "importing_country": fake.country(),
        "declaration_place_date": fake.city() + " - " + fake.date(),
        "declaration_signature": fake.name(),
        "certification_place_date": fake.city() + " - " + fake.date(),
        "certification_signature_stamp": fake.name()
    }

    # Call the API
    r = requests.post(RENDER_URL, json=data)

    timestamp = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    pdf_path = os.path.join(pdf_dir, f"APTA_{i}_{timestamp}.pdf")

    if r.status_code == 200:
        with open(pdf_path, "wb") as f:
            f.write(r.content)
    else:
        print("PDF failed", r.status_code)
        continue

    # CSV Report
    csv_path = os.path.join(csv_dir, f"APTA_{i}_report.csv")

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Field", "Value"])
        for k, v in data.items():
            w.writerow([k, v])

        w.writerow([])
        w.writerow(["Parameter", "Rating", "Remarks"])
        for p in parameters:
            s, msg = rating_block()
            w.writerow([p, s, msg])

    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent
    print(f"PDF {i}/50 saved → CPU {cpu}% | MEM {mem}% | time {round(time.time()-start,2)}s")

print("🎉 All 50 PDFs + CSV Generated Successfully!")
