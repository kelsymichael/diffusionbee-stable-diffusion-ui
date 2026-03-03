import threading
import uuid


class Job:
    def __init__(self) -> None:
        self.id = str(uuid.uuid4())
        self.stop_event = threading.Event()


class TaskManager:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}

    def create_job(self) -> Job:
        job = Job()
        self._jobs[job.id] = job
        return job

    def cancel_job(self, job_id: str) -> bool:
        job = self._jobs.get(job_id)
        if job:
            job.stop_event.set()
            return True
        return False

    def cancel_all(self) -> None:
        for job in self._jobs.values():
            job.stop_event.set()

    def remove_job(self, job_id: str) -> None:
        self._jobs.pop(job_id, None)
