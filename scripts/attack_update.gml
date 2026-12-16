// Jacques - per-frame attack logic.
if (attack == AT_JAB) {
    if (window == 1 && window_timer == 1) jab_loops = 0;

    // after hit 1: holding attack (or pressing it again) goes into the flurry; otherwise skip to the recovery
    if (window == 3) {
        if ((attack_down || attack_pressed) && window_timer >= 2) {
            window = 4;
            window_timer = 0;
        } else if (window_timer >= get_window_value(AT_JAB, 3, AG_WINDOW_LENGTH) - 1) {
            window = 7;
            window_timer = 0;
        }
    }

    // flurry: loops while attack is held or mashed, up to jab_max_loops, then flows into the finishing thrust.
    // attack_end() resets the hitbox groups so the four stabs can hit again on the next loop.
    if (window == 4 && window_timer >= get_window_value(AT_JAB, 4, AG_WINDOW_LENGTH) - 1) {
        jab_loops++;
        if ((attack_down || attack_pressed) && jab_loops < jab_max_loops) {
            window_timer = 0;
            attack_end();
        }
    }
}
