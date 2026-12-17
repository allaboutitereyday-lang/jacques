// Jacques - per-frame attack logic.

// Jab and tilts: on hit, special cancels into NSpecial (the combo slash), whatever the stick is doing; its first hit is
// always the rising cut. A press during hitpause is remembered and the cancel happens as hitpause ends (as the jab's tilt
// cancel does). NSpecial's first hit comes out 7 frames later, inside the jab's and tilts' hitstun.
if (attack == AT_JAB || attack == AT_FTILT || attack == AT_UTILT || attack == AT_DTILT) {
    if (window == 1 && window_timer == 1) ns_cancel = false;
    if (has_hit && special_pressed && !ns_cancel) {
        ns_cancel = true;
        clear_button_buffer(PC_SPECIAL_PRESSED);
    }
    if (ns_cancel && !hitpause) {
        ns_cancel = false;
        set_attack(AT_NSPECIAL);
        exit;
    }
}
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

// NSpecial (combo slash, after Marth; route idea from TheMH06's Workshop Roy). Hits 1-3 each run startup / active / ending
// in windows 3k+1 / 3k+2 / 3k+3. A press of special or attack during a swing or its ending queues the next swing, the stick
// picking it (up / forward or none / down); it starts once the ending has run 3 frames. No press: the move ends with the
// ending. Hit 4 is windows 22-24 (up: launcher), 25-27 (forward: lunge) or 28-30 (down: stab flurry).
if (attack == AT_NSPECIAL) {
    if (window == 1 && window_timer == 1) nspec_queue = -1;
    // this script ends the endings itself, so it stretches them on a whiff as the engine would (whifflag: x1.5)
    var nspec_len = get_window_value(AT_NSPECIAL, window, AG_WINDOW_LENGTH);
    if (!has_hit && get_window_value(AT_NSPECIAL, window, AG_WINDOW_HAS_WHIFFLAG)) nspec_len = floor(nspec_len * 1.5);
    if (window >= 2 && window <= 21 && window % 3 != 1 && nspec_queue == -1 && (special_pressed || attack_pressed)) {
        nspec_queue = 1;
        if (!joy_pad_idle) {
            if (joy_dir > 10 && joy_dir < 170) nspec_queue = 0;
            else if (joy_dir > 190 && joy_dir < 350) nspec_queue = 2;
        }
        clear_button_buffer(PC_SPECIAL_PRESSED);
        clear_button_buffer(PC_ATTACK_PRESSED);
    }
    if (window <= 21 && window % 3 == 0) {
        if (nspec_queue != -1 && window_timer >= 3) {
            var hit_done = (window == 3) ? 1 : ((window <= 12) ? 2 : 3);
            window = 4 + 9 * (hit_done - 1) + 3 * nspec_queue;
            window_timer = 0;
            nspec_queue = -1;
        } else if (window_timer >= nspec_len - 1) {
            set_state(free ? PS_IDLE_AIR : PS_IDLE);
        }
    }
    if ((window == 24 || window == 27) && window_timer >= nspec_len - 1) {
        set_state(free ? PS_IDLE_AIR : PS_IDLE);
    }
    // Bloodlust: the lunge flings the blood bolt off the point
    if (window == 26 && window_timer == 1 && !hitpause && bloodlust_on) {
        create_hitbox(AT_NSPECIAL, 25, x + 98 * spr_dir, y - 42);
    }
    // in the air he hangs on the swings (as Marth does), and almost stops falling once one has hit, so the chain stays together
    if (free) vsp = min(vsp, has_hit ? 0.5 : 2);
    // and his step forward on each swing dies out in the air as it does on the ground, so he does not pass the target
    if (free) hsp *= 0.9;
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
