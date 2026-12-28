import os
def work(job):
    if job.get("ends_its_process"):
        os._exit(1)
    return {"id": job["id"], "orbit": "o", "status": "completed"}
