
import random

from config import ROUTING, ARRIVAL_RATE


def customer_process(env, customer_id, network):

    current_queue = 1

    print(
        f"\n{env.now:.3f}: "
        f"Customer {customer_id} enters the network"
    )

    while current_queue is not None:
        visit = yield env.process(
            network.serve(customer_id, current_queue)
        )

        print(
            f"{env.now:.3f}: "
            f"Customer {customer_id} "
            f"finished Queue {current_queue}"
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

        if current_queue is None:
            print(
                f"{env.now:.3f}: "
                f"Customer {customer_id} exits the network"
            )

        else:
            print(
                f"{env.now:.3f}: "
                f"Customer {customer_id} moves to "
                f"Queue {current_queue}"
            )
