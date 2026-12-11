
import simpy
import random

from config import SERVICE_RATES


class QueueNetwork:

    def __init__(self, env):
        
        self.env = env

        self.servers = {
            queue_id: simpy.Resource(
                env,
                capacity=1
            )
            for queue_id in SERVICE_RATES
        }

    
    def serve(self, customer_id, queue_id):
        
        server = self.servers[queue_id]
        service_rate = SERVICE_RATES[queue_id]
        arrival_time = self.env.now

        print(
            f"{self.env.now:.3f}: "
            f"Customer {customer_id} arrives at Queue {queue_id}"
        )

        with server.request() as request:
            yield request
            service_start = self.env.now
            waiting_time = service_start - arrival_time

            print(
                f"{self.env.now:.3f}: "
                f"Customer {customer_id} starts service "
                f"at Queue {queue_id}"
            )

            service_time = random.expovariate(service_rate)
            yield self.env.timeout(service_time)

        departure_time = self.env.now

        print(
            f"{self.env.now:.3f}: "
            f"Customer {customer_id} leaves Queue {queue_id}"
        )

        return {
            "arrival": arrival_time,
            "service_start": service_start,
            "departure": departure_time,
            "waiting": waiting_time,
            "service": service_time
        }

