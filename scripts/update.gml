// Jacques - per-frame logic.

// Bloodlust (docs/KIT.md). Off: the meter drains slowly once he has gone 3 seconds without landing a hit. On: it runs
// for bloodlust_time frames, the vial draining as it goes, then empties.
if (bloodlust_on) {
    bloodlust_timer--;
    bloodlust = 100 * bloodlust_timer / bloodlust_time;
    if (bloodlust_timer <= 0) {
        bloodlust_on = false;
        bloodlust = 0;
        bloodlust_idle = 0;
    }
    // blood drips off him: off the blade side, from shoulder to hip
    if (get_gameplay_time() % 9 == 0 && !hitpause) {
        var d = spawn_hit_fx(x + spr_dir * (random_func(0, 36, true) - 8), y - 24 - random_func(1, 44, true), bl_drip);
        d.depth = depth - 1;
    }
} else {
    bloodlust_idle++;
    if (bloodlust_idle > 180 && bloodlust > 0) bloodlust = max(0, bloodlust - 0.05);
}
if (bloodlust_flash > 0) bloodlust_flash--;

// movement: faster while it runs (bl_base holds init.gml's numbers)
var m = bloodlust_on ? bl_boost : 1;
walk_speed = bl_base[0] * m;
initial_dash_speed = bl_base[1] * m;
dash_speed = bl_base[2] * m;
air_max_speed = bl_base[3] * m;
air_accel = bl_base[4] * m;
max_jump_hsp = bl_base[5] * m;

// outline: pulses from dark red to blood red while it runs, back to black after
if (bloodlust_on && get_gameplay_time() % 2 == 0) {
    var p = (sin(get_gameplay_time() / 7) + 1) / 2;
    outline_color = [round(70 + 130 * p), round(6 + 10 * p), round(20 + 26 * p)];
    init_shader();
    bloodlust_outlined = true;
} else if (!bloodlust_on && bloodlust_outlined) {
    outline_color = [0, 0, 0];
    init_shader();
    bloodlust_outlined = false;
}
