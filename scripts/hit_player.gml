// Jacques - on landing a hit.

// Bloodlust: each hit fills the meter by its damage, tippers (custom hitbox value 80) twice as much. When it fills it
// switches on: a burst of blood off him, and update.gml runs it from there.
if (!bloodlust_on) {
    var tip = get_hitbox_value(my_hitboxID.attack, my_hitboxID.hbox_num, 80);
    bloodlust = min(100, bloodlust + my_hitboxID.damage * (tip ? 2.4 : 1.2));
    bloodlust_idle = 0;
    if (bloodlust >= 100) {
        bloodlust_on = true;
        bloodlust_timer = bloodlust_time;
        bloodlust_flash = 30;
        spawn_hit_fx(x, y - 40, bl_splash);
        sound_play(asset_get("sfx_blow_heavy2"), false, noone, 1, 0.7);
    }
}
