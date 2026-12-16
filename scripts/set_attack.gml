// Jacques - TESTING ONLY: attacks without art yet play the jab, so the character can be tested in game.
// Add each attack to this list as its sprite and attacks/<name>.gml are added.
if (attack != AT_JAB && attack != AT_FTILT && attack != AT_UTILT && attack != AT_DTILT
    && attack != AT_NAIR && attack != AT_FAIR && attack != AT_BAIR && attack != AT_UAIR && attack != AT_DAIR
    && attack != AT_FSTRONG && attack != AT_USTRONG && attack != AT_DSTRONG && attack != AT_DATTACK
    && attack != AT_NSPECIAL && attack != AT_FSPECIAL && attack != AT_USPECIAL && attack != AT_DSPECIAL && attack != AT_TAUNT) {
    attack = AT_JAB;
}
