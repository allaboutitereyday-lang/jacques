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
