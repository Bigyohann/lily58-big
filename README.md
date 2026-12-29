# Lily58 & Corne v3 — Config ZMK

Configuration ZMK partagée pour deux claviers split sans fil (`nice_nano//zmk`) :
- **Lily58** (écrans `nice!view`)
- **Corne v3 MX** (écrans OLED SSD1306 + full LED, éteintes au démarrage)

## Schémas des touches & combos

### Lily58
![Lily58 keymap](./lily58.svg)

### Corne v3
![Corne keymap](./corne.svg)

## Architecture

- [`config/base.dtsi`](./config/base.dtsi) : configuration partagée (couches, `magic_shift`, `smart_mouse`, `smart_lt`, `swapper` / `swapper_win`, `dot_spc`, `conditional_layers`).
- [`config/features/`](./config/features/) : `hrm.dtsi` (`QUICK_TAP_MS=175`), `combos.dtsi`, `macros.dtsi` (flèches + accents français macOS QWERTY U.S.), `morph.dtsi` (`lpar_lt`, `rpar_gt`, `bspc_del`), `mouse.dtsi`.
- [`config/lily58.keymap`](./config/lily58.keymap) / [`config/lily58.conf`](./config/lily58.conf)
- [`config/corne.keymap`](./config/corne.keymap) / [`config/corne.conf`](./config/corne.conf)
- [`scripts/draw_keymaps.py`](./scripts/draw_keymaps.py) : génère `lily58.yaml`, `lily58.svg`, `corne.yaml`, `corne.svg` avec **tous les combos**.

## Raccourcis utiles

| Raccourci | Action |
|---|---|
| `Space + Enter` | `NumWord` (couche chiffres auto) |
| `Y + U` | `Cmd+Tab` (macOS) / `Alt+Tab` (Windows) |
| `B + N` | Basculer `Macos` ↔ `Windows` |
| `Lower + Raise` | Activer `Dev` |
| `Dev + I/O/P/N/M/,/.` | `é è ê à ù ç €` (macOS QWERTY U.S.) |
| `Lower + Shift gauche` *(Corne)* | Allumer / éteindre les LED (`RGB_TOG`) |
| `Shift + Backspace` | `Delete` |
| Double-tap `.` | `. ` + sticky shift |

## Flash & réappairage des moitiés

1. Flash `settings_reset.uf2` sur les deux moitiés (double-tap reset → copier le `.uf2`).
2. Flash `*_left.uf2` sur la gauche et `*_right.uf2` sur la droite.
3. Appuie **en même temps 1 fois** sur le bouton reset des deux moitiés et attends 5–10 s.
