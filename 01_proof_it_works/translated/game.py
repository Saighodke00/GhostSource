#!/usr/bin/env python3
"""
TRANSLATED VERSION — Stage 3 output.
Ported from recovered/cleaned_pseudocode.c (itself reverse-engineered from
a stripped binary with no access to the original C source).
Reads commands from stdin, one per line/whitespace token, same as the C version.
"""
import sys

state = {
    "turn": 1,
    "monster_hp": 40,
    "player_hp": 30,
    "player_def": 0,
}

def print_status():
    print(f"--- Turn {state['turn']} ---")
    print(f"Player HP: {state['player_hp']} | Monster HP: {state['monster_hp']}")

def monster_damage():
    if state["turn"] % 3 == 0:
        return 6 + 4
    return 6

def do_attack():
    state["monster_hp"] -= 8
    print("You attack for 8 damage!")
    if state["monster_hp"] <= 0:
        print("Monster defeated! You win!")
        return
    mdmg = monster_damage()
    taken = max(0, mdmg - state["player_def"])
    state["player_hp"] -= taken
    print(f"Monster hits you for {taken} damage!")
    state["player_def"] = 0

def do_defend():
    state["player_def"] = 5
    print(f"You brace yourself, reducing next damage by {state['player_def']}.")
    mdmg = monster_damage()
    taken = max(0, mdmg - state["player_def"])
    state["player_hp"] -= taken
    print(f"Monster hits you for {taken} damage!")
    state["player_def"] = 0

def do_heal():
    state["player_hp"] = min(30, state["player_hp"] + 6)
    print("You heal 6 HP.")
    mdmg = monster_damage()
    taken = max(0, mdmg - state["player_def"])
    state["player_hp"] -= taken
    print(f"Monster hits you for {taken} damage!")
    state["player_def"] = 0

def main():
    tokens = sys.stdin.read().split()
    idx = 0
    print("Welcome to Dungeon Battle!")
    print_status()
    while True:
        if state["player_hp"] <= 0:
            print("You have been defeated. Game over.")
            break
        if state["monster_hp"] <= 0:
            break
        if idx >= len(tokens):
            break
        cmd = tokens[idx]; idx += 1
        if cmd == "attack":
            do_attack()
        elif cmd == "defend":
            do_defend()
        elif cmd == "heal":
            do_heal()
        elif cmd == "quit":
            print("You fled the dungeon.")
            break
        else:
            print("Unknown command.")
            state["turn"] += 1
            continue
        state["turn"] += 1
        if state["player_hp"] > 0 and state["monster_hp"] > 0:
            print_status()

if __name__ == "__main__":
    main()
