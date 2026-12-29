# Roadmap

- 50 new pictures a second at the right race speed: find the game's time step (it seems to have a lower limit of about 1/33 s, see NOTES) and
  see whether a mod can bring it to 1/50 together with a faster console processor. Off until then.
- `[video] dithering = "off"` in game.toml (compared, see NOTES: the console's pattern hides the textures at 4x).
- HD road: on the first track the two passes wash out the grain of the ground, which looks plainer than the original (take-0.2.0, picture
  f0450). Keep the grain on the grounds.
- HD textures of the track editor pages (`CD/TEDIT/`) and of `CD/LEVELS/FRON/TEXTURE.BIN`: find where the game shows them.
- HD car cards: the smallest letters are rounded wrong ("DUST MITE" reads almost "DUSY MITE"), from pass 1 on.
