
import random

from config import ROUTING


def customer_process(
    env,
    customer_id,
    network,
    monitor,
    measurement_start
):
    current_queue = 1
    network_arrival = env.now

    monitor.customer_enters_network()

    while current_queue is not None:

        yield env.process(
            network.serve(customer_id, current_queue)
        )

        destinations = list(
            ROUTING[current_queue].keys()
        )

        probabilities = list(
            ROUTING[current_queue].values()
        )

        current_queue = random.choices(
            destinations,
            weights=probabilities,
            k=1
        )[0]

    network_departure = env.now

    monitor.customer_leaves_network()

    if network_arrival >= measurement_start:
        monitor.network_responses.append(
            network_departure - network_arrival
        )
