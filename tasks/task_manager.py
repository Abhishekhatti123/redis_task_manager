
from redis_client import get_redis_connection

# Initialize Redis connection
r = get_redis_connection()


TASKS_KEY = "tasks"  # Redis list to store task IDs
UNIQUE_TASKS_KEY = "unique_tasks"  # Redis sorted set for unique tasks

import time

def add_unique_task(description, score=None):
	"""
	Add a task to the sorted set if it doesn't already exist.
	Score can be a timestamp or priority. Returns True if added, False if duplicate.
	"""
	if score is None:
		score = time.time()
	# ZADD NX only adds if not exists (Redis-py: nx=True)
	added = r.zadd(UNIQUE_TASKS_KEY, {description: score}, nx=True)
	return bool(added)

def list_unique_tasks():
	"""
	List all unique tasks in the sorted set, ordered by score.
	"""
	tasks = r.zrange(UNIQUE_TASKS_KEY, 0, -1, withscores=True)
	return [(desc.decode(), score) for desc, score in tasks]

def delete_unique_task(description):
	"""
	Remove a task from the sorted set by description.
	"""
	return r.zrem(UNIQUE_TASKS_KEY, description)

def add_task(description):
	task_id = r.incr("task:id")
	task_key = f"task:{task_id}"
	r.hset(task_key, mapping={"description": description, "completed": 0})
	r.rpush(TASKS_KEY, task_id)
	return task_id

def list_tasks():
	task_ids = r.lrange(TASKS_KEY, 0, -1)
	tasks = []
	for tid in task_ids:
		task_key = f"task:{tid.decode()}"
		data = r.hgetall(task_key)
		if data:
			tasks.append({
				"id": tid.decode(),
				"description": data.get(b"description", b"").decode(),
				"completed": bool(int(data.get(b"completed", b"0")))
			})
	return tasks

def complete_task(task_id):
	task_key = f"task:{task_id}"
	if r.exists(task_key):
		r.hset(task_key, "completed", 1)
		return True
	return False

def delete_task(task_id):
	task_key = f"task:{task_id}"
	r.lrem(TASKS_KEY, 0, task_id)
	r.delete(task_key)
