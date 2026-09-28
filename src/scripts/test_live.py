import asyncio
import httpx
import time
import os

async def run():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8000/api") as client:
        # Create case
        print("Creating case...")
        r = await client.post("/cases", json={"name": "E2E Test", "description": "Testing the flow"})
        if r.status_code != 200:
            print("Failed to create case:", r.text)
            return
        case_id = r.json()["id"]
        print(f"Case created: {case_id}")
        
        # Upload evidence
        demo_dir = os.path.join(os.path.dirname(__file__), "..", "demo-data", "jamtara")
        files_to_upload = ["transactions.csv", "sim_records.csv"]
        
        for fname in files_to_upload:
            path = os.path.join(demo_dir, fname)
            if not os.path.exists(path):
                print(f"Skipping {fname}, not found.")
                continue
            print(f"Uploading {fname}...")
            with open(path, "rb") as f:
                r = await client.post(f"/cases/{case_id}/evidence", files={"file": (fname, f, "text/csv")})
                if r.status_code != 200:
                    print(f"Failed to upload {fname}:", r.text)
                    return
        
        # Start investigation
        print("Starting investigation...")
        r = await client.post(f"/cases/{case_id}/investigate")
        if r.status_code != 202:
            print("Failed to start investigation:", r.text)
            return
            
        job_id = r.json()["job_id"]
        print(f"Investigation started. Job ID: {job_id}")
        
        # Poll status
        while True:
            r = await client.get(f"/cases/{case_id}")
            status = r.json()["status"]
            print(f"Status: {status}")
            if status in ["COMPLETED", "FAILED"]:
                break
            time.sleep(1)
            
        if status == "FAILED":
            print("Investigation failed!")
            # Get job details
            r = await client.get(f"/cases/{case_id}/jobs")
            print("Jobs:", r.text)
            return
            
        print("Investigation completed!")
        
        # Get result
        r = await client.get(f"/cases/{case_id}/result")
        print("Result:", r.text[:200] + "...")
        
        # Get report
        r = await client.get(f"/cases/{case_id}/report?format=markdown")
        print("Report generated successfully:", len(r.text), "bytes")

if __name__ == "__main__":
    asyncio.run(run())
