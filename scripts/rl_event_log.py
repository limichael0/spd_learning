from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List


EVENT_PREFIX = "RL_EVENT "


@dataclass(frozen=True)
class RlEvent:
    raw: str
    fields: Dict[str, str]

    @property
    def event_type(self) -> str:
        return self.fields.get("type", "unknown")

    @property
    def episode(self) -> int | None:
        value = self.fields.get("episode")
        if value is None:
            return None
        try:
            return int(value)
        except ValueError:
            return None


def parse_event_line(line: str) -> RlEvent | None:
    marker = line.find(EVENT_PREFIX)
    if marker == -1:
        return None

    payload = line[marker + len(EVENT_PREFIX) :].strip()
    if not payload:
        return None

    fields: Dict[str, str] = {}
    for token in payload.split():
        if "=" not in token:
            continue
        key, value = token.split("=", 1)
        fields[key] = value

    if not fields:
        return None

    return RlEvent(raw=line.rstrip("\n"), fields=fields)


def parse_event_lines(lines: Iterable[str]) -> List[RlEvent]:
    events: List[RlEvent] = []
    for line in lines:
        event = parse_event_line(line)
        if event is not None:
            events.append(event)
    return events


def parse_event_file(path: str | Path) -> List[RlEvent]:
    file_path = Path(path)
    return parse_event_lines(file_path.read_text(encoding="utf-8").splitlines())


def group_by_episode(events: Iterable[RlEvent]) -> Dict[int, List[RlEvent]]:
    grouped: Dict[int, List[RlEvent]] = {}
    for event in events:
        if event.episode is None:
            continue
        grouped.setdefault(event.episode, []).append(event)
    return grouped


def summarize_episode(events: List[RlEvent]) -> Dict[str, int | str | None]:
    summary: Dict[str, int | str | None] = {
        "episode": None,
        "seed": None,
        "hero": None,
        "ready_events": 0,
        "action_events": 0,
        "action_rejected_events": 0,
        "max_depth_seen": None,
        "last_hp": None,
        "last_max_hp": None,
        "last_visible_enemies": None,
    }

    for event in events:
        fields = event.fields
        if summary["episode"] is None:
            summary["episode"] = event.episode

        if event.event_type == "episode_start":
            summary["seed"] = fields.get("seed")
            summary["hero"] = fields.get("hero")
        elif event.event_type == "ready":
            summary["ready_events"] += 1
            depth = _parse_int(fields.get("depth"))
            if depth is not None:
                current = summary["max_depth_seen"]
                if current is None or depth > current:
                    summary["max_depth_seen"] = depth
            summary["last_hp"] = _parse_int(fields.get("hp"))
            summary["last_max_hp"] = _parse_int(fields.get("max_hp"))
            summary["last_visible_enemies"] = _parse_int(fields.get("visible_enemies"))
        elif event.event_type == "action":
            summary["action_events"] += 1
        elif event.event_type == "action_rejected":
            summary["action_rejected_events"] += 1

    return summary


def _parse_int(value: str | None) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except ValueError:
        return None
