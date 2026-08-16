/*
 * DUNGEON BATTLE - a tiny deterministic console game.
 * Reads commands from stdin: "attack", "defend", "heal", "quit"
 * Fully deterministic (no randomness) so we can verify a translated
 * version behaves EXACTLY the same by diffing stdout.
 */
#include <stdio.h>
#include <string.h>

int player_hp   = 30;
int player_def  = 0;      // temporary defense bonus, resets each turn
int monster_hp  = 40;
int monster_atk = 6;
int turn        = 1;

void print_status() {
    printf("--- Turn %d ---\n", turn);
    printf("Player HP: %d | Monster HP: %d\n", player_hp, monster_hp);
}

// Monster attack pattern is deterministic: alternates strong/weak hit
int monster_damage() {
    if (turn % 3 == 0) {
        return monster_atk + 4;   // strong hit every 3rd turn
    }
    return monster_atk;
}

void do_attack() {
    int dmg = 8;
    monster_hp -= dmg;
    printf("You attack for %d damage!\n", dmg);
    if (monster_hp <= 0) {
        printf("Monster defeated! You win!\n");
        return;
    }
    int mdmg = monster_damage();
    int taken = mdmg - player_def;
    if (taken < 0) taken = 0;
    player_hp -= taken;
    printf("Monster hits you for %d damage!\n", taken);
    player_def = 0;
}

void do_defend() {
    player_def = 5;
    printf("You brace yourself, reducing next damage by %d.\n", player_def);
    int mdmg = monster_damage();
    int taken = mdmg - player_def;
    if (taken < 0) taken = 0;
    player_hp -= taken;
    printf("Monster hits you for %d damage!\n", taken);
    player_def = 0;
}

void do_heal() {
    int heal = 6;
    player_hp += heal;
    if (player_hp > 30) player_hp = 30;
    printf("You heal %d HP.\n", heal);
    int mdmg = monster_damage();
    int taken = mdmg - player_def;
    if (taken < 0) taken = 0;
    player_hp -= taken;
    printf("Monster hits you for %d damage!\n", taken);
    player_def = 0;
}

int main() {
    char cmd[16];
    printf("Welcome to Dungeon Battle!\n");
    print_status();

    while (1) {
        if (player_hp <= 0) {
            printf("You have been defeated. Game over.\n");
            break;
        }
        if (monster_hp <= 0) {
            break;
        }
        if (scanf("%15s", cmd) != 1) {
            break;
        }
        if (strcmp(cmd, "attack") == 0) {
            do_attack();
        } else if (strcmp(cmd, "defend") == 0) {
            do_defend();
        } else if (strcmp(cmd, "heal") == 0) {
            do_heal();
        } else if (strcmp(cmd, "quit") == 0) {
            printf("You fled the dungeon.\n");
            break;
        } else {
            printf("Unknown command.\n");
            turn++;
            continue;
        }
        turn++;
        if (player_hp > 0 && monster_hp > 0) {
            print_status();
        }
    }
    return 0;
}
