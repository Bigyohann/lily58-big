# Lily58 & Corne v3 — ZMK Config

Shared ZMK configuration for two wireless split keyboards (`nice_nano//zmk`):
- **Lily58** (`nice!view` displays)
- **Corne v3 MX** (SSD1306 OLED displays + full RGB LEDs, off by default on boot)

## Keymaps & Combos

### Lily58
![Lily58 keymap](./lily58.svg)

### Corne v3
![Corne keymap](./corne.svg)

## Structure

- [`config/base.dtsi`](./config/base.dtsi): shared configuration (layers, `magic_shift`, `smart_mouse`, `smart_lt`, `swapper` / `swapper_win`, `dot_spc`, `conditional_layers`).
- [`config/features/`](./config/features/): `hrm.dtsi` (`QUICK_TAP_MS=175`), `combos.dtsi`, `macros.dtsi` (arrows + native macOS US-QWERTY French accents), `morph.dtsi` (`lpar_lt`, `rpar_gt`, `bspc_del`), `mouse.dtsi`.
- [`config/lily58.keymap`](./config/lily58.keymap) / [`config/lily58.conf`](./config/lily58.conf)
- [`config/corne.keymap`](./config/corne.keymap) / [`config/corne.conf`](./config/corne.conf)
- [`scripts/draw_keymaps.py`](./scripts/draw_keymaps.py): generates `lily58.yaml`, `lily58.svg`, `corne.yaml`, `corne.svg` with **all combos**.

## Useful Shortcuts

| Shortcut | Action |
|---|---|
| `Space + Enter` | `NumWord` (auto-disabling number layer) |
| `Y + U` | `Cmd+Tab` (macOS) / `Alt+Tab` (Windows) |
| `B + N` | Toggle `Macos` ↔ `Windows` |
| `Lower + Raise` | Activate `Dev` layer |
| `Dev + I/O/P/N/M/,/.` | `é è ê à ù ç €` (macOS US-QWERTY) |
| `Lower + Left Shift` *(Corne)* | Toggle RGB LEDs (`RGB_TOG`) |
| `Shift + Backspace` | `Delete` |
| Double-tap `.` | `. ` + sticky shift |

## Flashing & Re-pairing

1. Flash `settings_reset.uf2` onto both halves (double-tap reset → copy the `.uf2`).
2. Flash `*_left.uf2` onto the left half and `*_right.uf2` onto the right half.
3. Press the reset button **once on both halves at the same time** and wait 5–10 seconds.
