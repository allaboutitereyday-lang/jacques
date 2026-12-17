// Jacques - animation overrides.
// Hurt poses live in one strip (hurt_strip6) indexed by RoA's hurt_img; tumbling in the air plays hurt_tumble.
// Same approach as Kiryu's animation.gml (AnuraPixel).
switch (state) {
    case PS_TUMBLE: case PS_HITSTUN_LAND:
        hurt_img = 5;
        break;
    case PS_FLASHED: case PS_FROZEN:
        hurt_img = 1;
        break;
    case PS_BURIED:
        hurt_img = 2;
        break;
}
if (state_cat == SC_HITSTUN || state == PS_TUMBLE) {
    sprite_index = sprite_get("hurt");
    image_index = hurt_img;
    if (hurt_img == 5 && free) {
        sprite_index = sprite_get("hurt_tumble");
        image_index = state_timer * 0.1;
    }
}

// Strong charge: while a strong is held, loop the two charge frames (window 2) off strong_charge.
// Same approach as Kiryu's animation.gml (AnuraPixel).
if ((state == PS_ATTACK_GROUND || state == PS_ATTACK_AIR) && (attack == AT_FSTRONG || attack == AT_USTRONG || attack == AT_DSTRONG)
    && window == get_attack_value(attack, AG_STRONG_CHARGE_WINDOW) && strong_charge > 0) {
    image_index = get_window_value(attack, window, AG_WINDOW_ANIM_FRAME_START)
        + floor(strong_charge * 0.2) % get_window_value(attack, window, AG_WINDOW_ANIM_FRAMES);
}

// NSpecial charge: loop window 2's two frames for as long as the window lasts.
if ((state == PS_ATTACK_GROUND || state == PS_ATTACK_AIR) && attack == AT_NSPECIAL && window == 2) {
    image_index = get_window_value(attack, window, AG_WINDOW_ANIM_FRAME_START) + floor(window_timer / 6) % 2;
}

// Bloodlust: while it runs, every sprite that shows the rapier plays its blood-coated copy (look B, soaked tip:
// tools/build_bloodblade.py; init.gml lists them), and the plain one again once it ends. Same frames, so image_index
// carries over.
for (var i = 0; i < bl_count; i++) {
    if (bloodlust_on && sprite_index == bl_from[i]) { sprite_index = bl_to[i]; break; }
    if (!bloodlust_on && sprite_index == bl_to[i]) { sprite_index = bl_from[i]; break; }
}
