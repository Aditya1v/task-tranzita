
from queue import Queue, Empty
from threading import Thread, Event

from Jobs.jobs import update_job


task_queue = Queue(maxsize=100)

# Worker management
worker_thread = None
stop_event = Event()


# Add job to queue
def enqueue_job(job_id, file_path, filename, document_id):

  task = {
    "job_id": job_id, 
    "file_path": file_path,
    "filename": filename,
    "document_id": document_id
  }

  task_queue.put_nowait(task)
  print(f"Job added to queue: {job_id}")
  return task_queue.qsize()


# Worker function
def worker():

  from services.document_services import process_document

  print("Worker started. Waiting for jobs...")

  while not stop_event.is_set():

    try:
      # Get next job from queue
      task = task_queue.get(timeout=1)

    except Empty:
      continue

    try:

      job_id = task["job_id"]

      print(f"Processing Job: {job_id}")

      print(f"Worker picked job: {task['job_id']}")
      # Execute RAG pipeline
      process_document(
        job_id,
        task["file_path"],
        task["filename"],
        task["document_id"]
      )

      print(f"Worker completed job: {task['job_id']}")

      print(f"Finished Job: {job_id}")

    except Exception as e:

      update_job(
        task["job_id"],
        "FAILED",
        0,
        str(e)
      )

    finally:

      # Mark queue task as completed
      task_queue.task_done()


# Start worker
def start_worker():

  global worker_thread

  if worker_thread and worker_thread.is_alive():
    return

  stop_event.clear()

  worker_thread = Thread(
    target=worker,
    daemon=True,
    name="RAG-Worker"
  )

  worker_thread.start()


# Stop worker
def stop_worker():
  stop_event.set()

  if worker_thread and worker_thread.is_alive():
    worker_thread.join(timeout=5)


# Queue information
def get_queue_status():
  return {
    "pending_jobs": task_queue.qsize(),
    "max_capacity": task_queue.maxsize,
    "worker_running": (
      worker_thread.is_alive()
      if worker_thread else False
    )
  }


