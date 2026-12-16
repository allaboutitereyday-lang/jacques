// Jacques - per-frame attack logic.
if (attack == AT_JAB) {
    // the press that started the jab must not also start the flurry
    if (window == 1 && window_timer == 1) {
        jab_loops = 0;
        jab_queued = false;
        clear_button_buffer(PC_ATTACK_PRESSED);
    }

    // a second, fresh press during the thrust or its hold queues the flurry
    if ((window == 2 || window == 3) && attack_pressed) {
        jab_queued = true;
        clear_button_buffer(PC_ATTACK_PRESSED);
    }

    // after hit 1: go into the flurry only if a second press came; otherwise skip to the recovery
    if (window == 3) {
        if (jab_queued && window_timer >= 2) {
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
