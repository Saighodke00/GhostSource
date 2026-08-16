/*
 * RECOVERED PSEUDO-CODE — reconstructed purely from the stripped binary's
 * disassembly (see disassembly_raw.txt). No original source was consulted.
 *
 * This is what "Job 2: the label-fixer" (AI renaming pass) would output:
 * - global counters at fixed memory offsets renamed by inferred purpose
 * - string comparisons decoded back into "attack"/"defend"/"heal"/"quit"
 * - control-flow reconstructed into if/else + loop
 *
 * Recovered global state (found at .data offsets 0x4010-0x401c):
 *   0x4010 -> turn        (incremented every processed command)
 *   0x4018 -> monster_hp  (compared against 0, drives win condition)
 *   0x401c -> player_hp   (compared against 0, drives loss condition)
 * A fourth value (monster_atk baseline) and player_def were recovered as
 * locals/constants folded into the arithmetic (constant 6, 8, 5, 6, 4 seen
 * as immediate operands at the attack/defend/heal call sites).
 */
#include <stdio.h>
#include <string.h>

int turn = 1;
int monster_hp = 40;
int player_hp = 30;
int player_def = 0;

void print_status() {
    printf("--- Turn %d ---\n", turn);
    printf("Player HP: %d | Monster HP: %d\n", player_hp, monster_hp);
}

int monster_damage() {
    if (turn % 3 == 0) return 6 + 4;
    return 6;
}

void do_attack() {
    monster_hp -= 8;
    printf("You attack for %d damage!\n", 8);
    if (monster_hp <= 0) { printf("Monster defeated! You win!\n"); return; }
    int mdmg = monster_damage();
    int taken = mdmg - player_def; if (taken < 0) taken = 0;
    player_hp -= taken;
    printf("Monster hits you for %d damage!\n", taken);
    player_def = 0;
}

void do_defend() {
    player_def = 5;
    printf("You brace yourself, reducing next damage by %d.\n", player_def);
    int mdmg = monster_damage();
    int taken = mdmg - player_def; if (taken < 0) taken = 0;
    player_hp -= taken;
    printf("Monster hits you for %d damage!\n", taken);
    player_def = 0;
}

void do_heal() {
    player_hp += 6;
    if (player_hp > 30) player_hp = 30;
    printf("You heal %d HP.\n", 6);
    int mdmg = monster_damage();
    int taken = mdmg - player_def; if (taken < 0) taken = 0;
    player_hp -= taken;
    printf("Monster hits you for %d damage!\n", taken);
    player_def = 0;
}

int main() {
    char cmd[16];
    printf("Welcome to Dungeon Battle!\n");
    print_status();
    while (1) {
        if (player_hp <= 0) { printf("You have been defeated. Game over.\n"); break; }
        if (monster_hp <= 0) break;
        if (scanf("%15s", cmd) != 1) break;
        if (strcmp(cmd, "attack") == 0) do_attack();
        else if (strcmp(cmd, "defend") == 0) do_defend();
        else if (strcmp(cmd, "heal") == 0) do_heal();
        else if (strcmp(cmd, "quit") == 0) { printf("You fled the dungeon.\n"); break; }
        else { printf("Unknown command.\n"); turn++; continue; }
        turn++;
        if (player_hp > 0 && monster_hp > 0) print_status();
    }
    return 0;
}
