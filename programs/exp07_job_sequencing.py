def job_sequencing(jobs):
    jobs = sorted(jobs, key=lambda job: job[2], reverse=True)  # by profit
    max_deadline = max(job[1] for job in jobs)
    slots = [None] * max_deadline        # slots[t] = job done at time t+1
    total = 0
    for name, deadline, profit in jobs:
        # latest free slot on or before the deadline
        for t in range(min(deadline, max_deadline) - 1, -1, -1):
            if slots[t] is None:
                slots[t] = (name, profit)
                total += profit
                break
    return slots, total


# (job, deadline, profit)
jobs = [("J1", 2, 100), ("J2", 1, 19), ("J3", 2, 27),
        ("J4", 1, 25), ("J5", 3, 15)]

schedule, total = job_sequencing(jobs)
print("Selected jobs in time-slot order:")
for t, job in enumerate(schedule, start=1):
    if job:
        print(f"  Slot {t}: {job[0]}  (profit = {job[1]})")
print("Maximum profit:", total)
