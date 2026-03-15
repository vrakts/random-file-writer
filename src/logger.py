import queue

log_queue = queue.Queue()


def log(message):
    log_queue.put(message)


def get_log():
    messages = []

    while not log_queue.empty():
        messages.append(log_queue.get())

    return messages