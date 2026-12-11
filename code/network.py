
import random
import simpy

from config import SERVICE_RATES


class QueueNetwork:
    def __init__(
        self,
        env,
        monitor,
        measurement_start,
        measurement_end
    ):
        self.env = env
        self.monitor = monitor
        self.measurement_start = measurement_start
        self.measurement_end = measurement_end

        self.servers = {
            q: simpy.Resource(env, capacity=1)
            for q in SERVICE_RATES
        }

    def serve(self, customer_id, queue_id):
        server = self.servers[queue_id]
        service_rate = SERVICE_RATES[queue_id]

        arrival_time = self.env.now

        self.monitor.customer_enters_queue(queue_id)

        with server.request() as request:
            yield request

            service_start = self.env.now
            waiting_time = service_start - arrival_time

            self.monitor.customer_starts_service(queue_id)

            service_time = random.expovariate(
                service_rate
            )

            yield self.env.timeout(service_time)

            departure_time = self.env.now

            self.monitor.customer_leaves_queue(queue_id)

        if (
            self.measurement_start
            <= arrival_time
            < self.measurement_end
        ):
            self.monitor.visits[queue_id].append({
                "waiting": waiting_time,
                "response": departure_time - arrival_time
            })

        return {
            "arrival": arrival_time,
            "service_start": service_start,
            "departure": departure_time,
            "waiting": waiting_time,
            "service": service_time
        }
