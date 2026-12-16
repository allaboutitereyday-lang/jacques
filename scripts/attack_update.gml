// Jacques - per-frame attack logic.
if (attack == AT_JAB) {
    // the press that started the jab must not also start the flurry
    if (window == 1 && window_timer == 1) {
        jab_loops = 0;
        jab_queued = false;
        jab_cancel = -1;
        clear_button_buffer(PC_ATTACK_PRESSED);
    }

    // on hit, attack + a direction cancels the jab into that tilt (up: utilt, down: dtilt, either side: ftilt, turning
    // round if it is backward). The press is remembered during hitpause and the cancel happens as hitpause ends.
    // Attack with no direction still goes on to the flurry below.
    if (has_hit && window >= 2 && attack_pressed && jab_cancel == -1) {
        var back = (spr_dir == 1) ? left_down : right_down;
        var fwd = (spr_dir == 1) ? right_down : left_down;
        if (up_down) jab_cancel = AT_UTILT;
        else if (down_down) jab_cancel = AT_DTILT;
        else if (fwd || back) jab_cancel = AT_FTILT;
        jab_cancel_back = (jab_cancel == AT_FTILT && back);
        if (jab_cancel != -1) clear_button_buffer(PC_ATTACK_PRESSED);
    }
    if (jab_cancel != -1 && !hitpause) {
        var tilt = jab_cancel;
        jab_cancel = -1;
        if (jab_cancel_back) spr_dir = -spr_dir;
        set_attack(tilt);
        exit;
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

// NSpecial (blood bolt): hold special to charge in window 2. Letting go (after a short minimum) or reaching the end
// throws it; 24+ frames of charge throws the big bolt. The bolt is spawned at the point as window 4 starts.
if (attack == AT_NSPECIAL) {
    if (window == 1 && window_timer == 1) nspec_big = false;
    if (window == 2) {
        if ((!special_down && window_timer >= 4) || window_timer >= get_window_value(AT_NSPECIAL, 2, AG_WINDOW_LENGTH) - 1) {
            nspec_big = (window_timer >= 24);
            window = 3;
            window_timer = 0;
        }
    }
    if (window == 4 && window_timer == 1 && !hitpause) {
        create_hitbox(AT_NSPECIAL, nspec_big ? 2 : 1, x + 118 * spr_dir, y - 42);
    }
}

// DSpecial (blood ward): while he paints the ring and holds it (window 2) he cannot be hit; an enemy hitbox touching his hurtbox is
// caught and the ring bursts (window 4 on). Nothing caught: the ring runs down (window 3) and the move ends there.
if (attack == AT_DSPECIAL) {
    if (window == 2 || window == 4 || (window == 5 && window_timer < 4)) {
        invincible = true;
        invince_time = 2;
        ward_invince = true;
    } else if (ward_invince) {
        invincible = false;
        invince_time = 0;
        ward_invince = false;
    }
    if (window == 2) {
        var caught = noone;
        with (pHitBox) {
            if (player_id != other.id && hit_priority > 0 && place_meeting(x, y, other.hurtboxID)) caught = id;
        }
        if (caught != noone) {
            window = 4;
            window_timer = 0;
            if (!bloodlust_on) bloodlust = min(99, bloodlust + 20);   // Bloodlust: a counter feeds it (the burst fills it)
        }
    }
    if (window == 3 && window_timer >= get_window_value(AT_DSPECIAL, 3, AG_WINDOW_LENGTH) - 1) {
        set_state(free ? PS_IDLE_AIR : PS_IDLE);
    }
}
