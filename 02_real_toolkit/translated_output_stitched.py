#!/usr/bin/env python3
"""
AI-TRANSLATED VERSION — produced by orchestrator.py (Groq llama-3.3-70b-versatile)
Stage 2+3 output, stitched into one runnable file.

Original binary addresses → AI-renamed symbols:
  FUN_00101160 -> print_turn_info
  FUN_00101190 -> get_turn_result
  FUN_001011b0 -> handle_player_attack
  FUN_00101220 -> apply_damage_reduction
  FUN_00101290 -> handle_heal
  FUN_00101300 -> game_loop
  DAT_004010   -> current_turn
  DAT_00401c   -> player_health
  DAT_004018   -> monster_health
  DAT_004020   -> damage_reduction
"""
import sys

# ── Global state (recovered from .data section offsets) ───────────────────────
current_turn    = 1
monster_health  = 40
player_health   = 30
damage_reduction = 0


# ── FUN_00101160 → printTurnInfo ──────────────────────────────────────────────
def print_turn_info():
    print(f"--- Turn {current_turn} ---")
    print(f"Player HP: {player_health} | Monster HP: {monster_health}")


# ── FUN_00101190 → getTurnResult ─────────────────────────────────────────────
def get_turn_result():
    if current_turn % 3 == 0:
        return 10   # 0xa = strong hit every 3rd turn
    return 6


# ── FUN_001011b0 → handlePlayerAttack ────────────────────────────────────────
def handle_player_attack():
    global monster_health, player_health, damage_reduction
    monster_health -= 8
    print("You attack for 8 damage!")
    if monster_health <= 0:
        print("Monster defeated! You win!")
        return
    turn_result  = get_turn_result()
    damage_taken = max(0, turn_result - damage_reduction)
    player_health   -= damage_taken
    print(f"Monster hits you for {damage_taken} damage!")
    damage_reduction = 0


# ── FUN_00101220 → applyDamageReduction ──────────────────────────────────────
def apply_damage_reduction():
    global player_health, damage_reduction
    damage_reduction = 5
    print(f"You brace yourself, reducing next damage by {damage_reduction}.")
    turn_result  = get_turn_result()
    damage_taken = max(0, turn_result - damage_reduction)
    player_health   -= damage_taken
    print(f"Monster hits you for {damage_taken} damage!")
    damage_reduction = 0


# ── FUN_00101290 → handleHeal ────────────────────────────────────────────────
def handle_heal():
    global player_health, damage_reduction
    player_health = min(player_health + 6, 30)
    print("You heal 6 HP.")
    turn_result  = get_turn_result()
    damage_taken = max(0, turn_result - damage_reduction)
    player_health   -= damage_taken
    print(f"Monster hits you for {damage_taken} damage!")
    damage_reduction = 0


# ── FUN_00101300 → gameLoop (main) ───────────────────────────────────────────
def game_loop():
    global current_turn
    tokens = sys.stdin.read().split()
    idx = 0
    print("Welcome to Dungeon Battle!")
    print_turn_info()
    while True:
        if player_health <= 0:
            print("You have been defeated. Game over.")
            break
        if monster_health <= 0:
            break
        if idx >= len(tokens):
            break
        user_input = tokens[idx]; idx += 1
        if user_input == "attack":
            handle_player_attack()
        elif user_input == "defend":
            apply_damage_reduction()
        elif user_input == "heal":
            handle_heal()
        elif user_input == "quit":
            print("You fled the dungeon.")
            break
        else:
            print("Unknown command.")
            current_turn += 1
            continue
        current_turn += 1
        if player_health > 0 and monster_health > 0:
            print_turn_info()


if __name__ == "__main__":
    game_loop()
