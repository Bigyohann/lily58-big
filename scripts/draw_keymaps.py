#!/usr/bin/env python3
"""Parse Lily58 and Corne ZMK keymaps, inject all combos from combos.dtsi, and render SVGs."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
COMBOS_FILE = ROOT / "config" / "features" / "combos.dtsi"
CONFIG_FILE = ROOT / "keymap_drawer.config.yaml"

# Exact 42-key Corne positions matching zmk-helpers/key-labels/42.h
CORNE_42_KEYS = {
    "LT5": 0, "LT4": 1, "LT3": 2, "LT2": 3, "LT1": 4, "LT0": 5,
    "RT0": 6, "RT1": 7, "RT2": 8, "RT3": 9, "RT4": 10, "RT5": 11,
    "LM5": 12, "LM4": 13, "LM3": 14, "LM2": 15, "LM1": 16, "LM0": 17,
    "RM0": 18, "RM1": 19, "RM2": 20, "RM3": 21, "RM4": 22, "RM5": 23,
    "LB5": 24, "LB4": 25, "LB3": 26, "LB2": 27, "LB1": 28, "LB0": 29,
    "RB0": 30, "RB1": 31, "RB2": 32, "RB3": 33, "RB4": 34, "RB5": 35,
    "LH2": 36, "LH1": 37, "LH0": 38,
    "RH0": 39, "RH1": 40, "RH2": 41,
}

# Friendly labels for combo bindings
COMBO_LABELS = {
    "&tog 1": '"Win"',
    "&tog 2": '"Game"',
    "&smart_mouse": '"Mouse"',
    "&num_word RAISE": '"NumWord"',
    "&swapper": '"Win ⇄"',
    "&swapper_win": '"Win ⇄"',
    "&hml LS(LCTRL) TAB": '{t: "⇥", h: "⌃⇧"}',
    "&kp ESC": '"Esc"',
    "&kp LC(X)": '"Cut"',
    "&kp LC(INS)": '"Copy"',
    "&kp LS(INS)": '"Paste"',
    "&bspc_del": '{t: "⌫", s: "⌦"}',
    "&kp DEL": '"⌦"',
    "&kp LBKT": '{t: "[", s: "{"}',
    "&kp RBKT": '{t: "]", s: "}"}',
    "&lpar_lt": '{t: "(", s: "<", h: "⌥⇧"}',
    "&rpar_gt": '{t: ")", s: ">", h: "⌃⇧"}',
    "&kp AT": '"@"',
    "&kp HASH": '"#"',
    "&kp DLLR": '"$"',
    "&kp PRCNT": '"%"',
    "&kp GRAVE": '"`"',
    "&kp BSLH": '"\\\\"',
    "&kp EQUAL": '"="',
    "&kp TILDE": '"~"',
    "&kp CARET": '"^"',
    "&kp PLUS": '"+"',
    "&kp STAR": '"*"',
    "&kp AMPS": '"&"',
    "&kp UNDER": '"_"',
    "&kp MINUS": '"-"',
    "&kp FSLH": '"/"',
    "&kp PIPE": '"|"',
}

COMBO_ALIGN = {
    "cut": ("bottom", 0.25),
    "toggle_windows": ("top", 0.15),
    "num_word": ("bottom", 0.15),
}


def load_lily58_keys() -> dict[str, int]:
    keys: dict[str, int] = {}
    for line in (ROOT / "config" / "lily58keys.h").read_text().splitlines():
        m = re.match(r"#define\s+(\w+)\s+(\d+)", line)
        if m:
            keys[m.group(1)] = int(m.group(2))
    return keys


def parse_combos(keymap_keys: dict[str, int]) -> list[dict]:
    combos = []
    in_ifdef_ln5 = False
    for line in COMBOS_FILE.read_text().splitlines():
        s = line.strip()
        if s == "#ifdef LN5":
            in_ifdef_ln5 = True
            continue
        if s == "#endif" and in_ifdef_ln5:
            in_ifdef_ln5 = False
            continue
        if in_ifdef_ln5 and "LN5" not in keymap_keys:
            continue
        m = re.match(r"ZMK_COMBO\(\s*(\w+)\s*,\s*([^,]+),\s*([^,]+),\s*([^,]+),", s)
        if not m:
            continue
        name, binding, pos_str, layers_str = (g.strip() for g in m.groups())
        positions = [keymap_keys[p] for p in pos_str.split()]
        layers = [l.title() for l in layers_str.split()]
        k = COMBO_LABELS.get(binding, f'"{binding}"')
        entry = {"name": name, "p": positions, "k": k, "l": layers}
        if name in COMBO_ALIGN:
            entry["align"], entry["o"] = COMBO_ALIGN[name]
        combos.append(entry)
    return combos


def format_combos_yaml(combos: list[dict]) -> str:
    lines = ["combos:"]
    for c in combos:
        parts = [f"p: {c['p']}", f"k: {c['k']}", f"l: {c['l']}"]
        if "align" in c:
            parts.append(f"align: {c['align']}")
            parts.append(f"o: {c['o']}")
        lines.append("- {" + ", ".join(parts) + "}")
    return "\n".join(lines) + "\n"


MOD_LABELS = {
    "LCTRL": "Ctrl", "RCTRL": "Ctrl",
    "LALT": "Alt", "RALT": "Alt",
    "LGUI": "Gui", "RGUI": "Gui",
    "LSHFT": "Shift", "RSHFT": "Shift",
}

KEY_LABELS = {
    "SEMI": ";", "EXCL": "!", "AT": "@", "HASH": "#", "DOLLAR": "$",
    "AMPS": "&", "KP_MULTIPLY": "*", "LPAR": "(", "RPAR": ")",
    "ESC": "Esc", "TAB": "⇥",
}

LAYER_LABELS = {"5": "Dev", "DEV": "Dev"}


def prettify_raw_bindings(yaml_text: str) -> str:
    """Convert unparsed &hml, &hmr, and &smart_lt strings into clean tap/hold dicts."""
    def repl_hm(m: re.Match) -> str:
        mod = MOD_LABELS.get(m.group(1), m.group(1))
        key = KEY_LABELS.get(m.group(2), m.group(2))
        return f"{{t: '{key}', h: '{mod}'}}"

    def repl_lt(m: re.Match) -> str:
        layer = LAYER_LABELS.get(m.group(1), m.group(1))
        key = KEY_LABELS.get(m.group(2), m.group(2))
        return f"{{t: '{key}', h: '{layer}'}}"

    yaml_text = re.sub(r"'&hm[lr]\s+(\w+)\s+(\w+)'", repl_hm, yaml_text)
    yaml_text = re.sub(r"'&smart_lt\s+(\w+)\s+(\w+)'", repl_lt, yaml_text)
    return yaml_text


def render(kb: str, keymap_keys: dict[str, int]) -> None:
    keymap_path = ROOT / "config" / f"{kb}.keymap"
    yaml_path = ROOT / f"{kb}.yaml"
    svg_path = ROOT / f"{kb}.svg"

    subprocess.run(
        ["keymap", "-c", str(CONFIG_FILE), "parse", "-z", str(keymap_path), "-o", str(yaml_path)],
        check=True,
    )
    combos = parse_combos(keymap_keys)
    content = prettify_raw_bindings(yaml_path.read_text()).rstrip() + "\n" + format_combos_yaml(combos)
    yaml_path.write_text(content)

    subprocess.run(
        ["keymap", "-c", str(CONFIG_FILE), "draw", str(yaml_path), "-o", str(svg_path)],
        check=True,
    )
    print(f"{kb}: rendered {svg_path.name} with {len(combos)} combos")


def main() -> int:
    render("lily58", load_lily58_keys())
    render("corne", CORNE_42_KEYS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
