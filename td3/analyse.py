
import math


def wilson_interval(errors, total=20, z=1.96):
    """Calculate the 95% Wilson confidence interval."""
    p = errors / total

    denominator = 1 + z**2 / total

    centre = (p + z**2 / (2 * total)) / denominator

    half_width = (
        z * math.sqrt(
            p * (1 - p) / total
            + z**2 / (4 * total**2)
        ) / denominator
    )

    return centre - half_width, centre + half_width


def total_cost(call_cost, errors, abstentions,
               error_cost, abstention_cost, total=20):
    """Calculate total cost per question."""
    return (
        call_cost
        + (errors / total) * error_cost
        + (abstentions / total) * abstention_cost
    )


if __name__ == "__main__":
    lower, upper = wilson_interval(errors=2, total=20)

    print("=== WILSON INTERVAL ===")
    print(f"Lower bound: {lower * 100:.2f}%")
    print(f"Upper bound: {upper * 100:.2f}%")

    print("\n=== TOTAL COST EXAMPLE ===")
    cost = total_cost(
        call_cost=0.01,
        errors=2,
        abstentions=0,
        error_cost=10,
        abstention_cost=2
    )
    print(f"Total cost per question: ${cost:.4f}")
