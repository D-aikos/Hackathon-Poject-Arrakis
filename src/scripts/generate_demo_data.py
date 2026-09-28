import os
import json
import csv
import random
from datetime import datetime, timedelta, timezone

# Fix seed for reproducibility (D-10/B.1)
RANDOM_SEED = 1337
random.seed(RANDOM_SEED)

BASE_DATE = datetime(2026, 3, 9, 8, 0, 0, tzinfo=timezone.utc)

def generate_jamtara_data():
    out_dir = os.path.join(os.path.dirname(__file__), "..", "demo-data", "jamtara")
    gt_dir = os.path.join(os.path.dirname(__file__), "..", "demo-data", "ground_truth")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(gt_dir, exist_ok=True)

    transactions = []
    call_logs = []
    sim_records = []
    device_logs = []
    persons = []
    ip_logs = []

    def format_ts(dt):
        return dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    # B.2 Roster
    coordinator = {"id": "PER-001", "name": "V. Sharma", "phone": "+91 90000 00001", "sim": "SIM-001", "account": "ACC-900"}
    persons.append({"person_id": coordinator["id"], "name": coordinator["name"], "phone_number": coordinator["phone"], "account_id": coordinator["account"]})

    mules = [
        {"id": "PER-002", "name": "Mule A", "phone": "+91 90000 00002", "sim": "SIM-002", "accounts": ["ACC-101", "ACC-102"], "device": "DEV-A"},
        {"id": "PER-003", "name": "Mule B", "phone": "+91 90000 00003", "sim": "SIM-003", "accounts": ["ACC-103"], "device": "DEV-A"},
        {"id": "PER-004", "name": "Mule C", "phone": "+91 90000 00004", "sim": "SIM-004", "accounts": ["ACC-104", "ACC-105"], "device": "DEV-B"},
        {"id": "PER-005", "name": "Mule D", "phone": "+91 90000 00005", "sim": "SIM-005", "accounts": ["ACC-106"], "device": "DEV-C"},
    ]

    for m in mules:
        persons.append({"person_id": m["id"], "name": m["name"], "phone_number": m["phone"], "account_id": m["accounts"][0]})
        sim_records.append({"sim_id": m["sim"], "phone_number": m["phone"], "customer_id": m["id"], "status": "ACTIVE", "activation_time": format_ts(BASE_DATE - timedelta(days=random.randint(1,7)))})

    ips = {
        "DEV-A": ["203.0.113.45", "198.51.100.23"],
        "DEV-B": ["203.0.113.45", "198.51.100.23"],
        "DEV-C": ["203.0.113.45", "198.51.100.77"]
    }

    burners = ["BURN-1", "BURN-2"]

    # B.3 Episode template for victims
    victims = []
    for i in range(1, 13):
        v_id = f"PER-1{i:02d}"
        v_acc = f"ACC-V{i:03d}"
        v_phone = f"+91 90000 1{i:03d}"
        v_name = f"Victim {i}"
        
        persons.append({"person_id": v_id, "name": v_name, "phone_number": v_phone, "account_id": v_acc})
        victims.append({"id": v_id, "account": v_acc, "phone": v_phone})

        # assign victim to mule
        if i <= 4: mule = mules[0]
        elif i <= 6: mule = mules[1]
        elif i <= 10: mule = mules[2]
        else: mule = mules[3]

        mule_acc = random.choice(mule["accounts"])
        dev = mule["device"]
        ip = random.choice(ips[dev])

        t0 = BASE_DATE + timedelta(hours=i*2, minutes=random.randint(1, 59))

        call_logs.append({
            "call_id": f"C-{i*10}", "caller_phone": coordinator["phone"], "receiver_phone": mule["phone"],
            "duration_seconds": random.randint(30, 120), "tower_id": "TWR-014", "timestamp": format_ts(t0 - timedelta(minutes=10))
        })
        
        sim_records.append({
            "sim_id": f"SIM-V{i}B", "phone_number": v_phone, "customer_id": random.choice(burners),
            "status": "ACTIVE", "activation_time": format_ts(t0)
        })

        device_logs.append({
            "event_id": f"DL-{i*100}", "device_id": dev, "account_id": v_acc,
            "ip_address": ip, "action": "OTP_VERIFIED", "event_timestamp": format_ts(t0 + timedelta(minutes=15))
        })

        amt = random.randint(25, 95) * 1000
        transactions.append({
            "transaction_id": f"TXN-{i*10}", "sender_account": v_acc, "receiver_account": mule_acc,
            "amount": amt, "timestamp": format_ts(t0 + timedelta(minutes=20))
        })

        device_logs.append({
            "event_id": f"DL-{i*100+1}", "device_id": dev, "account_id": mule_acc,
            "ip_address": ip, "action": "LOGIN", "event_timestamp": format_ts(t0 + timedelta(minutes=26))
        })

        transactions.append({
            "transaction_id": f"TXN-{i*10+1}", "sender_account": mule_acc, "receiver_account": coordinator["account"],
            "amount": int(amt * 0.9), "timestamp": format_ts(t0 + timedelta(minutes=29))
        })

    # Noise and decoys
    # Decoy 1
    device_logs.append({
        "event_id": "DL-D1-1", "device_id": "DEV-L1", "account_id": "ACC-L1",
        "ip_address": "192.0.2.10", "action": "LOGIN", "event_timestamp": format_ts(BASE_DATE)
    })
    device_logs.append({
        "event_id": "DL-D1-2", "device_id": "DEV-L1", "account_id": "ACC-L2",
        "ip_address": "192.0.2.10", "action": "LOGIN", "event_timestamp": format_ts(BASE_DATE + timedelta(hours=1))
    })

    # Add extra random noise to hit target counts (~255 TXN, ~80 calls, etc)
    # Fill noise later if needed, but keeping it minimal for functional tests.
    for i in range(150):
        transactions.append({
            "transaction_id": f"TXN-NOISE-{i}", "sender_account": f"ACC-N{i}", "receiver_account": f"ACC-M1" if i<30 else f"ACC-N{i+1000}",
            "amount": random.randint(10, 5000), "timestamp": format_ts(BASE_DATE + timedelta(hours=i))
        })
    for i in range(50):
        call_logs.append({
            "call_id": f"C-NOISE-{i}", "caller_phone": f"+91 90000 {2000+i}", "receiver_phone": f"+91 90000 {3000+i}",
            "duration_seconds": random.randint(10, 300), "tower_id": f"TWR-N{i%5}", "timestamp": format_ts(BASE_DATE + timedelta(hours=i))
        })

    def save_csv(filename, data):
        if not data: return
        filepath = os.path.join(out_dir, filename)
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
            
    save_csv("transactions.csv", transactions)
    save_csv("call_logs.csv", call_logs)
    save_csv("sim_records.csv", sim_records)
    save_csv("device_logs.csv", device_logs)
    save_csv("persons.csv", persons)
    save_csv("ip_logs.csv", ip_logs)

    # Ground truth
    gt = {
        "scenario": "jamtara_sim_swap",
        "seed": RANDOM_SEED,
        "expected_pattern": "SIM_SWAP_ENABLED_UPI_FRAUD",
        "coordinator_entity_ids": ["PERSON:" + coordinator["id"]],
        "mule_entity_ids": ["PERSON:" + m["id"] for m in mules],
        "victim_entity_ids": ["PERSON:" + v["id"] for v in victims],
        "mule_account_entity_ids": ["ACCOUNT:ACC-101","ACCOUNT:ACC-102","ACCOUNT:ACC-103","ACCOUNT:ACC-104","ACCOUNT:ACC-105","ACCOUNT:ACC-106"],
        "collector_account_entity_id": "ACCOUNT:ACC-900",
        "shared_ip_entity_ids": ["IP:203.0.113.45"],
        "shared_device_entity_ids": ["DEVICE:DEV-A","DEVICE:DEV-B","DEVICE:DEV-C"],
        "hierarchy_edges": [{"parent": "PERSON:" + coordinator["id"], "child": "PERSON:" + m["id"]} for m in mules],
        "decoys": {"not_mules": ["ACCOUNT:ACC-M1","DEVICE:DEV-L1"], "not_victims": []},
        "required_findings": [
            {"key":"shared_device_infrastructure","entity_any_of":["DEVICE:DEV-A"],"min_evidence_files":2},
            {"key":"sim_activation_precedes_activity","min_evidence_files":3},
            {"key":"funds_move_through_mules_to_collector","entity_any_of":["ACCOUNT:ACC-900"],"min_evidence_files":2}
        ],
        "expected_counts": {
            "evidence_records": len(transactions) + len(call_logs) + len(sim_records) + len(device_logs) + len(persons) + len(ip_logs),
            "entities": 0,
            "relationships": 0
        }
    }

    with open(os.path.join(gt_dir, "jamtara.json"), 'w', encoding='utf-8') as f:
        json.dump(gt, f, indent=2)

    print("Demo data generated successfully.")

if __name__ == "__main__":
    generate_jamtara_data()
