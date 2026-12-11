
import os
import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv(
    os.path.join("results", "summary_results.csv")
)
df = df.set_index("Metric")


def plot_queue_metric(metric, theoretical, ylabel, title, filename):
    queues = [1, 2, 3, 4]

    means = [
        df.loc[f"Q{q}_{metric}", "Mean"]
        for q in queues
    ]

    lower_errors = [
        df.loc[f"Q{q}_{metric}", "Mean"]
        - df.loc[f"Q{q}_{metric}", "Lower_CI"]
        for q in queues
    ]

    upper_errors = [
        df.loc[f"Q{q}_{metric}", "Upper_CI"]
        - df.loc[f"Q{q}_{metric}", "Mean"]
        for q in queues
    ]

    plt.figure(figsize=(8, 5))

    plt.errorbar(
        queues,
        means,
        yerr=[lower_errors, upper_errors],
        fmt="o",
        capsize=5,
        label="Simulation mean (95% CI)"
    )

    plt.plot(
        queues,
        theoretical,
        marker="s",
        linestyle="--",
        label="Theoretical value"
    )

    plt.xticks(queues, [f"Queue {q}" for q in queues])
    plt.xlabel("Queue")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join("results", filename), dpi=300)
    plt.show()


plot_queue_metric(
    "L",
    [2.0, 0.8, 2.0, 2.0],
    "Average customers",
    "Average number of customers in each queue",
    "queue_population.png"
)

plot_queue_metric(
    "LQ",
    [1.3333, 0.3556, 1.3333, 1.3333],
    "Average waiting customers",
    "Average queue length",
    "queue_waiting.png"
)

plot_queue_metric(
    "rho",
    [0.6667, 0.4444, 0.6667, 0.6667],
    "Utilization",
    "Server utilization",
    "queue_utilization.png"
)

plot_queue_metric(
    "W",
    [0.6, 0.6, 1.0, 0.6],
    "Time units",
    "Average time spent at each queue",
    "queue_response_time.png"
)

plot_queue_metric(
    "WQ",
    [0.4, 0.2667, 0.6667, 0.4],
    "Time units",
    "Average waiting time at each queue",
    "queue_waiting_time.png"
)



for metric, theoretical, ylabel, filename in [
    ("N", 6.8, "Average customers in network", "network_population.png"),
    ("R", 2.2667, "Time units", "network_response_time.png")
]:
    mean = df.loc[metric, "Mean"]
    lower = df.loc[metric, "Lower_CI"]
    upper = df.loc[metric, "Upper_CI"]

    plt.figure(figsize=(6, 4))

    plt.errorbar(
        ["Simulation"],
        [mean],
        yerr=[[mean - lower], [upper - mean]],
        fmt="o",
        capsize=5,
        label="Simulation mean (95% CI)"
    )

    plt.axhline(
        theoretical,
        linestyle="--",
        label="Theoretical value"
    )

    plt.ylabel(ylabel)
    plt.title(f"Network metric: {metric}")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join("results", filename), dpi=300)
    plt.show()
