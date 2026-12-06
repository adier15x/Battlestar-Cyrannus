#!/usr/bin/env python3
"""Regresiones de los cambios acumulativos sobre una copia de la revisión base."""
import argparse
from collections import Counter
from pathlib import Path

from auditar import parse


CAMPAIGN_ADDITIONS = {
    "BSG Campaign Colonial Vigil Evacuation",
    "BSG Campaign Cylon Broken Halo Recorder",
    "BSG Campaign Joint Relief Crossing",
    "BSG Campaign Forgewater Market Recovery",
    "BSG Campaign Obsidian Market Recovery",
}


def keymap(nodes, kind):
    return {n.tokens[1]: n for n in nodes if n.key == kind and len(n.tokens) > 1}


def contained(node, *tokens):
    return any(child.tokens == tokens for child in node.walk())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--base", required=True, type=Path)
    cli.add_argument("--repo", default=Path.cwd(), type=Path)
    cli.add_argument("--historical", action="store_true",
                     help="Exige el contenido exacto de la entrega original de Campaign Evolution")
    args = cli.parse_args()
    before = list(parse(args.base, []))
    after = list(parse(args.repo, []))
    base_missions = keymap(before, "mission")
    missions = keymap(after, "mission")
    assert base_missions.keys() <= missions.keys()
    additions = missions.keys() - base_missions.keys()
    assert CAMPAIGN_ADDITIONS <= additions, CAMPAIGN_ADDITIONS - additions
    for kind in ("event", "news", "start", "ship", "outfit"):
        assert keymap(before, kind).keys() <= keymap(after, kind).keys(), kind
    if args.historical:
        assert additions == CAMPAIGN_ADDITIONS, additions - CAMPAIGN_ADDITIONS
        before_ships = Counter(x.tokens for x in before if x.key == "ship")
        after_ships = Counter(x.tokens for x in after if x.key == "ship")
        assert before_ships == after_ships

    tylium = missions["BSG Tylium Cylon Interception"]
    assert contained(tylium, "deadline", "12", "0")
    assert contained(tylium, "event", "BSG Tylium Rival Convoy Arrives", "13")
    for faction in ("Colonial", "Cylon"):
        ghost = missions[f"BSG {faction} Ghost 08"]
        assert contained(ghost.children_named("to", "accept")[0], "has", "flagship attribute: cargo scan power")
        choice = missions[f"BSG {faction} Undertow Prelude 3"]
        assert contained(choice, "has", "flagship attribute: outfit scan power")
        assert contained(choice, "goto", "silent")

    colonial = missions["BSG Campaign Colonial Vigil Evacuation"]
    cylon = missions["BSG Campaign Cylon Broken Halo Recorder"]
    for mission, side in ((colonial, "colonial"), (cylon, "cylon")):
        for phase in ("abort", "fail", "complete"):
            assert contained(mission.children_named("on", phase)[0], "clear", f"bsg wing {side} deployed")
        assert contained(mission, "has", f"bsg start {side}")
    assert contained(colonial, "npc", "save", "accompany")
    assert contained(cylon, "npc", "board", "save")
    for result in ("shared", "restricted"):
        assert contained(cylon, "set", f"bsg evolution broken halo {result}")
    relief = missions["BSG Campaign Joint Relief Crossing"]
    assert contained(relief, "passengers", "36")
    acceptance = relief.children_named("to", "accept")[0]
    assert contained(acceptance, "flagship base attribute: hull", ">=", "30000000")
    assert contained(acceptance, "flagship bays: Fighter", ">=", "6")
    assert contained(acceptance, "flagship bays: Drone", ">=", "6")

    events = keymap(after, "event")
    systems = keymap(after, "system")
    for port, system, commodity, price, state, before_price in (
        ("Forgewater", "Forgewater", "Tylium", "990", "forgewater", "920"),
        ("Obsidian", "Obsidian Works", "Equipment", "510", "obsidian", "280"),
    ):
        shortage, recovery = (events[f"BSG Evolution {port} {action}"] for action in ("Shortage", "Recovery"))
        assert contained(shortage, "set", f"bsg evolution {state} shortage")
        assert contained(recovery, "clear", f"bsg evolution {state} shortage")
        assert contained(shortage, "trade", commodity, price)
        original = next(x for x in before if x.tokens == systems[system].tokens and x.children_named("trade"))
        assert contained(original, "trade", commodity, before_price)
        assert contained(recovery, "trade", commodity, before_price)
    print("Regresiones verificadas: identificadores, plazos, escaneo, retiro, decisión, capacidad y mercados.")


if __name__ == "__main__":
    main()
