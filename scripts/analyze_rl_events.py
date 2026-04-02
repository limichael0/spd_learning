from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rl_event_log import group_by_episode, parse_event_file, summarize_episode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze SPD RL_EVENT logs.")
    parser.add_argument("logfile", type=Path, help="Path to a text log containing RL_EVENT lines.")
    parser.add_argument(
        "--plot",
        action="store_true",
        help="Render a basic matplotlib plot for each episode if matplotlib is installed.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    events = parse_event_file(args.logfile)
    if not events:
        print("No RL_EVENT lines found.")
        return 1

    grouped = group_by_episode(events)
    print(f"Parsed {len(events)} RL_EVENT lines across {len(grouped)} episode(s).")
    print()

    for episode, episode_events in sorted(grouped.items()):
        summary = summarize_episode(episode_events)
        print(
            "episode={episode} seed={seed} hero={hero} ready={ready} actions={actions} "
            "rejected={rejected} max_depth={max_depth} last_hp={hp}/{max_hp} visible_enemies={visible}".format(
                episode=summary["episode"],
                seed=summary["seed"],
                hero=summary["hero"],
                ready=summary["ready_events"],
                actions=summary["action_events"],
                rejected=summary["action_rejected_events"],
                max_depth=summary["max_depth_seen"],
                hp=summary["last_hp"],
                max_hp=summary["last_max_hp"],
                visible=summary["last_visible_enemies"],
            )
        )

    if args.plot:
        return plot_episodes(grouped)

    return 0


def plot_episodes(grouped) -> int:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed, so plotting is unavailable.", file=sys.stderr)
        return 1

    for episode, events in sorted(grouped.items()):
        ready_steps = []
        depths = []
        hp_values = []

        for event in events:
            if event.event_type != "ready":
                continue
            fields = event.fields
            ready_steps.append(int(fields["ready_step"]))
            depths.append(int(fields["depth"]))
            hp_values.append(int(fields["hp"]))

        if not ready_steps:
            continue

        fig, ax1 = plt.subplots()
        ax1.set_title(f"Episode {episode}")
        ax1.set_xlabel("Ready Step")
        ax1.set_ylabel("Depth", color="tab:blue")
        ax1.plot(ready_steps, depths, color="tab:blue", marker="o")
        ax1.tick_params(axis="y", labelcolor="tab:blue")

        ax2 = ax1.twinx()
        ax2.set_ylabel("HP", color="tab:red")
        ax2.plot(ready_steps, hp_values, color="tab:red", marker="x")
        ax2.tick_params(axis="y", labelcolor="tab:red")

        fig.tight_layout()

    plt.show()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
