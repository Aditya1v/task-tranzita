import uuid

jobs={}

# creating jobs for each document
def create_job(filename):

  job_id = str(uuid.uuid4())

  jobs[job_id] = {
    "job_id" : job_id,
    "filename": filename,
    "status": "PENDING",
    "progress":0,
    "message": "Job created successfully"
  }

  return job_id

# updating each job
def update_job( job_id, status, progress, message):
  if job_id in jobs:
    jobs[job_id].update({
      "status": status,
      "progress": progress,
      "message": message
    })

# get each job 
def get_job(job_id):
  return jobs.get(job_id)