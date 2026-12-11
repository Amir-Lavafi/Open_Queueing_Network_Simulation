
import random
import simpy

from config import ARRIVAL_RATE
from monitor import QueueMonitor
from network import QueueNetwork
from customer import customer_process


WARMUP_TIME = 10_000
MEASUREMENT_TIME = 100_000

MEASUREMENT_START = WARMUP_TIME
MEASUREMENT_END = WARMUP_TIME + MEASUREMENT_TIME


def customer_generator(env, network, monitor):
    customer_id = 0

    while True:
        interarrival_time = random.expovariate(
            ARRIVAL_RATE
        )

        remaining = MEASUREMENT_END - env.now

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
                network,
                monitor,
                MEASUREMENT_START
            )
        )


def measurement_controller(env, monitor):
    yield env.timeout(WARMUP_TIME)

    monitor.start_measurement()

    yield env.timeout(MEASUREMENT_TIME)

    queue_results, network_average = (
        monitor.get_time_averages(
            MEASUREMENT_START,
            MEASUREMENT_END
        )
    )

    return queue_results, network_average


def run_simulation():
    random.seed(42)

    env = simpy.Environment()

    monitor = QueueMonitor(
        env,
        queue_ids=[1, 2, 3, 4]
    )

    network = QueueNetwork(
        env,
        monitor,
        MEASUREMENT_START
    )

    env.process(
        customer_generator(env, network, monitor)
    )

    controller = env.process(
        measurement_controller(env, monitor)
    )

    env.run()

    queue_results, network_average = controller.value

    print("\n--- Queue Statistics ---")

    for q in [1, 2, 3, 4]:
        visits = monitor.visits[q]

        avg_waiting = (
            sum(v["waiting"] for v in visits) / len(visits)
            if visits else 0
        )

        avg_response = (
            sum(v["response"] for v in visits) / len(visits)
            if visits else 0
        )

        stats = queue_results[q]

        print(f"\nQueue {q}")
        print(f"L:   {stats['L']:.4f}")
        print(f"LQ:  {stats['LQ']:.4f}")
        print(f"W:   {avg_response:.4f}")
        print(f"WQ:  {avg_waiting:.4f}")
        print(f"rho: {stats['rho']:.4f}")

    print("\n--- Network Statistics ---")

    responses = monitor.network_responses

    avg_response = (
        sum(responses) / len(responses)
        if responses else 0
    )

    print(f"N: {network_average:.4f}")
    print(f"R: {avg_response:.4f}")

    print("\nSimulation completed.")


if __name__ == "__main__":
    run_simulation()
