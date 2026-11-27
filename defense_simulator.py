import argparse
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class AttemptEvent:
    elapsed_seconds: int
    source: str
    account: str


@dataclass(frozen=True)
class SimulationResult:
    event: AttemptEvent
    recent_failures: int
    decision: str


SCENARIO = (
    AttemptEvent(0, "192.0.2.10", "demo-account"),
    AttemptEvent(10, "192.0.2.10", "demo-account"),
    AttemptEvent(15, "192.0.2.11", "demo-account"),
    AttemptEvent(20, "192.0.2.10", "demo-account"),
    AttemptEvent(30, "192.0.2.10", "demo-account"),
    AttemptEvent(40, "192.0.2.10", "demo-account"),
    AttemptEvent(75, "192.0.2.10", "demo-account"),
)


def simulate(events, threshold=4, window_seconds=60):
    if threshold < 1:
        raise ValueError("threshold must be at least 1")
    if window_seconds < 1:
        raise ValueError("window_seconds must be at least 1")

    history = defaultdict(list)
    results = []
    for event in events:
        key = (event.source, event.account)
        recent = [
            timestamp
            for timestamp in history[key]
            if event.elapsed_seconds - timestamp < window_seconds
        ]
        if len(recent) >= threshold:
            decision = "RATE-LIMITED"
        else:
            recent.append(event.elapsed_seconds)
            decision = (
                "THRESHOLD REACHED"
                if len(recent) == threshold
                else "OBSERVED"
            )

        history[key] = recent
        results.append(
            SimulationResult(
                event=event,
                recent_failures=len(recent),
                decision=decision,
            )
        )
    return results


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def main():
    parser = argparse.ArgumentParser(
        description="Replay a fixed offline authentication-defense scenario."
    )
    parser.add_argument("--threshold", type=positive_int, default=4)
    parser.add_argument("--window-seconds", type=positive_int, default=60)
    args = parser.parse_args()

    print("Offline simulation only: no credentials or network requests are used.")
    print(
        f"Policy: {args.threshold} failures per source/account "
        f"within {args.window_seconds} seconds"
    )
    print("TIME  SYNTHETIC SOURCE  ACCOUNT       RECENT  DECISION")
    for result in simulate(
        SCENARIO,
        threshold=args.threshold,
        window_seconds=args.window_seconds,
    ):
        event = result.event
        print(
            f"{event.elapsed_seconds:>4}s  {event.source:<16}  "
            f"{event.account:<12}  {result.recent_failures:>6}  "
            f"{result.decision}"
        )


if __name__ == "__main__":
    main()
