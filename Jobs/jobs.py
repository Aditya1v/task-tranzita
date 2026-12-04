import uuid
from threading import Lock

jobs={}

jobs_lock = Lock()

# creating jobs for each document
def create_job(filename):

  job_id = str(uuid.uuid4())

  jobs[job_id] = {
    "job_id" : job_id,
    "filename": filename,
    "status": "QUEUED",
    "progress":0,
    "message": "Waiting in queue"
  }

  return job_id

# updating each job
def update_job( job_id, status, progress, message):
  with jobs_lock:
    if job_id in jobs:
      jobs[job_id].update({
        "status": status,
        "progress": progress,
        "message": message
      })

# get each job 
def get_job(job_id):
  with jobs_lock:
    job = jobs.get(job_id)
    return job.copy() if job else None