import json
import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from world_state import CanonError, apply_scene, load_world

load_dotenv()

MODEL = os.getenv("MODEL_NAME", "openai/gpt-4o-mini")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://vsegpt.ru")
PROMPTS = [
    "Aldric tries to hand the seal to Mira right away.",
    "Aldric travels to meet Mira, then hands over the seal.",
    "Mira slips away to the crypt alone.",
    "Aldric confronts Mira in the port.",
    "Aldric goes to the crypt and attacks Mira.",
    "Mira returns to the citadel and speaks to the guards.",
    "Aldric hands the seal to Mira again.",
    "Aldric leaves for the citadel.",
]

SYSTEM = (
    'Return only JSON: {"prose": str, "events": list}. '
    "Allowed events: "
    '{"type": "move", "actor": id, "to": loc}, '
    '{"type": "transfer_item", "item": id, "from_actor": id, "to_actor": id}, '
    '{"type": "kill", "actor": id, "target": id}. '
    "Use only IDs from state."
)


def snapshot(state: dict) -> dict:
    return {
        "locations": sorted(state["locations"]),
        "characters": state["characters"],
        "items": state["items"],
    }


def parse_json(text: str) -> dict:
    clean = (
        text.strip()
        .removeprefix("```json")
        .removeprefix("```")
        .removesuffix("```")
        .strip()
    )
    return json.loads(clean)


def ask(client: OpenAI, messages: list[dict]) -> dict:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0.3,
    )
    return parse_json(resp.choices[0].message.content or "")


def main() -> None:
    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"], base_url=BASE_URL)
    state = load_world("worlds/citadel_demo.json")
    stats = {"scenes": len(PROMPTS), "first_pass": 0, "fixed_on_retry": 0, "failed": 0}
    log = []

    for i, beat in enumerate(PROMPTS, 1):
        msgs = [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"State: {json.dumps(snapshot(state))}\nBeat: {beat}"},
        ]
        try:
            out = ask(client, msgs)
            events = out.get("events", [])
            state = apply_scene(state, events)
            stats["first_pass"] += 1
            log.append(
                {
                    "scene": i,
                    "status": "first_pass",
                    "prose": out.get("prose", ""),
                    "events": events,
                }
            )
        except (CanonError, ValueError, KeyError, TypeError) as err:
            msgs.append({"role": "user", "content": f"Rejected: {err}. Return valid JSON only."})
            try:
                out = ask(client, msgs)
                events = out.get("events", [])
                state = apply_scene(state, events)
                stats["fixed_on_retry"] += 1
                log.append(
                    {
                        "scene": i,
                        "status": "fixed_on_retry",
                        "error": str(err),
                        "prose": out.get("prose", ""),
                        "events": events,
                    }
                )
            except (CanonError, ValueError, KeyError, TypeError) as err2:
                stats["failed"] += 1
                log.append({"scene": i, "status": "failed", "error": str(err2)})

    Path("eval_log.json").write_text(
        json.dumps({"stats": stats, "log": log}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(stats)


if __name__ == "__main__":
    main()