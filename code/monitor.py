
class QueueMonitor:
    def __init__(self, env, queue_ids):
        self.env = env
        self.queue_ids = queue_ids

        self.system_size = {
            q: 0 for q in queue_ids
        }

        self.waiting_size = {
            q: 0 for q in queue_ids
        }

        self.busy = {
            q: 0 for q in queue_ids
        }

        self.system_area = {
            q: 0.0 for q in queue_ids
        }

        self.waiting_area = {
            q: 0.0 for q in queue_ids
        }

        self.busy_area = {
            q: 0.0 for q in queue_ids
        }

        self.last_update = {
            q: 0.0 for q in queue_ids
        }

        self.network_size = 0
        self.network_area = 0.0
        self.network_last_update = 0.0

        self.visits = {
            q: [] for q in queue_ids
        }

        self.network_responses = []

    def update_queue(self, queue_id):
        now = self.env.now
        elapsed = now - self.last_update[queue_id]

        self.system_area[queue_id] += (
            self.system_size[queue_id] * elapsed
        )

        self.waiting_area[queue_id] += (
            self.waiting_size[queue_id] * elapsed
        )

        self.busy_area[queue_id] += (
            self.busy[queue_id] * elapsed
        )

        self.last_update[queue_id] = now

    def update_network(self):
        now = self.env.now
        elapsed = now - self.network_last_update

        self.network_area += (
            self.network_size * elapsed
        )

        self.network_last_update = now

    def customer_enters_queue(self, queue_id):
        self.update_queue(queue_id)

        self.system_size[queue_id] += 1
        self.waiting_size[queue_id] += 1

    def customer_starts_service(self, queue_id):
        self.update_queue(queue_id)

        self.waiting_size[queue_id] -= 1
        self.busy[queue_id] = 1

    def customer_leaves_queue(self, queue_id):
        self.update_queue(queue_id)

        self.system_size[queue_id] -= 1
        self.busy[queue_id] = 0

    def customer_enters_network(self):
        self.update_network()
        self.network_size += 1

    def customer_leaves_network(self):
        self.update_network()
        self.network_size -= 1

    def get_time_averages(self, start_time, end_time):
        duration = end_time - start_time

        results = {}

        for q in self.queue_ids:
            self.update_queue(q)

            results[q] = {
                "L": self.system_area[q] / duration,
                "LQ": self.waiting_area[q] / duration,
                "rho": self.busy_area[q] / duration
            }

        self.update_network()

        network_average = (
            self.network_area / duration
        )

        return results, network_average

    
    def start_measurement(self):
        now = self.env.now

        for q in self.queue_ids:
            self.system_area[q] = 0.0
            self.waiting_area[q] = 0.0
            self.busy_area[q] = 0.0
            self.last_update[q] = now

        self.network_area = 0.0
        self.network_last_update = now

