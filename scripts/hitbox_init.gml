// Jacques - each hitbox as it is made.
// Bloodlust's blood edge (custom hitbox value 81) only exists while Bloodlust is full. While it is, his normals deal
// 20% more damage and 10% more knockback, and hit with a splash of blood.
var edge = 0;
var normal = (attack == AT_JAB || attack == AT_FTILT || attack == AT_UTILT || attack == AT_DTILT || attack == AT_DATTACK
    || attack == AT_NAIR || attack == AT_FAIR || attack == AT_BAIR || attack == AT_UAIR || attack == AT_DAIR
    || attack == AT_FSTRONG || attack == AT_USTRONG || attack == AT_DSTRONG);
with (player_id) edge = get_hitbox_value(other.attack, other.hbox_num, 81);
if (edge && !player_id.bloodlust_on) {
    destroyed = true;                       // gone, and in case it lasts the frame it is made in, harmless
    image_xscale = 0;
    image_yscale = 0;
    for (var i = 0; i < array_length(can_hit); i++) can_hit[i] = false;
} else if (normal && player_id.bloodlust_on) {
    damage = ceil(damage * 1.2);
    kb_value *= 1.1;
    kb_scale *= 1.1;
    hit_effect = player_id.bl_splash;
}
