// Jacques - drawn behind him. Bloodlust: while it runs, a red haze round him, pulsing with the outline.
if (bloodlust_on) {
    var a = 0.22 + 0.12 * sin(get_gameplay_time() / 7);
    gpu_set_fog(1, make_colour_rgb(200, 16, 46), 0, 1);
    for (var i = 0; i < 4; i++) {
        var ox = (i == 0) ? 2 : ((i == 1) ? -2 : 0), oy = (i == 2) ? 2 : ((i == 3) ? -2 : 0);
        draw_sprite_ext(sprite_index, image_index, x + draw_x + ox, y + draw_y + oy, 2 * spr_dir, 2, spr_angle, c_white, a);
    }
    gpu_set_fog(0, c_white, 0, 0);
}
