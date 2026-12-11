
import os
import random
import simpy
import numpy as np
import pandas as pd

from config import ARRIVAL_RATE
from monitor import QueueMonitor
from network import QueueNetwork
from customer import customer_process


WARMUP_TIME = 10_000
MEASUREMENT_TIME = 100_000

MEASUREMENT_START = WARMUP_TIME
MEASUREMENT_END = WARMUP_TIME + MEASUREMENT_TIME

NUMBER_OF_REPLICATIONS = 5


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

    return monitor.get_time_averages(
        MEASUREMENT_START,
        MEASUREMENT_END
    )


def average(values):
    return float(np.mean(values)) if values else float("nan")


def run_replication(seed):
    random.seed(seed)

    env = simpy.Environment()

    monitor = QueueMonitor(
        env,
        queue_ids=[1, 2, 3, 4]
    )

    network = QueueNetwork(
        env,
        monitor,
        MEASUREMENT_START,
        MEASUREMENT_END
    )

    env.process(
        customer_generator(env, network, monitor)
    )

    controller = env.process(
        measurement_controller(env, monitor)
    )

    env.run()

    queue_results, network_average = controller.value

    results = {}

    for q in [1, 2, 3, 4]:
        visits = monitor.visits[q]

        results[f"Q{q}_L"] = queue_results[q]["L"]
        results[f"Q{q}_LQ"] = queue_results[q]["LQ"]
        results[f"Q{q}_rho"] = queue_results[q]["rho"]

        results[f"Q{q}_W"] = average([
            visit["response"] for visit in visits
        ])

        results[f"Q{q}_WQ"] = average([
            visit["waiting"] for visit in visits
        ])

    results["N"] = network_average
    results["R"] = average(monitor.network_responses)

    return results


def calculate_confidence_interval(values):
    mean = np.mean(values)
    std = np.std(values, ddof=1)
    standard_error = std / np.sqrt(len(values))

    critical_value = 2.045

    margin = critical_value * standard_error

    return mean, mean - margin, mean + margin


def run_experiment():
    all_results = []

    for run_number in range(NUMBER_OF_REPLICATIONS):
        seed = 1000 + run_number

        print(
            f"Running replication "
            f"{run_number + 1}/{NUMBER_OF_REPLICATIONS}..."
        )

        results = run_replication(seed)
        all_results.append(results)

    metric_names = all_results[0].keys()

    print("\n--- Final Results (95% Confidence Intervals) ---")
    print(
        f"{'Metric':<12}"
        f"{'Mean':>12}"
        f"{'Lower CI':>12}"
        f"{'Upper CI':>12}"
    )

    for metric in metric_names:
        values = [
            result[metric] for result in all_results
        ]

        mean, lower, upper = (
            calculate_confidence_interval(values)
        )

        print(
            f"{metric:<12}"
            f"{mean:>12.4f}"
            f"{lower:>12.4f}"
            f"{upper:>12.4f}"
        )

    replications_df = pd.DataFrame(all_results)

    os.makedirs("results", exist_ok=True)

    replications_df.to_csv(
        os.path.join("results", "replication_results.csv"),
        index=False
    )

    summary = []

    for metric in replications_df.columns:
        values = replications_df[metric].dropna()

        mean, lower, upper = calculate_confidence_interval(
            values
        )

        summary.append({
            "Metric": metric,
            "Mean": mean,
            "Lower_CI": lower,
            "Upper_CI": upper
        })

    summary_df = pd.DataFrame(summary)

    summary_df.to_csv(
        os.path.join("results", "summary_results.csv"),
        index=False
    )

    print("\nResults saved successfully.")

if __name__ == "__main__":
    run_experiment()
