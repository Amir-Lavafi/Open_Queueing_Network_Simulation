
import random
import simpy

from config import ARRIVAL_RATE
from network import QueueNetwork
from customer import customer_process


SIMULATION_TIME = 100


def customer_generator(env, network):

    customer_id = 0

    while True:
        interarrival_time = random.expovariate(
            ARRIVAL_RATE
        )

        remaining = SIMULATION_TIME - env.now

        if interarrival_time >= remaining:
            if remaining > 0:
                yield env.timeout(remaining)
            return

        yield env.timeout(interarrival_time)
        customer_id += 1

        env.process(
            customer_process(
                env,
                customer_id,
                network
            )
        )


def run_simulation():

    random.seed(42)
    env = simpy.Environment()
    network = QueueNetwork(env)

    env.process(
        customer_generator(env, network)
    )

    env.run()
    
    print("\nSimulation completed.")


if __name__ == "__main__":
    run_simulation()
