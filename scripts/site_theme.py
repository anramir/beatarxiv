"""Theme palettes and first-paint initialization for generated BeatArXiv pages."""

import json

THEME_STORAGE_KEY = "beatarxiv-theme"

# Standard developer & academic themes (light and dark), stored as CSS custom-property palettes.
THEMES: list[dict[str, str]] = [
    {
        "id": "paper-light", "scheme": "light",
        "label": "Paper (Light)",
        "bg": "#f7f5f0", "bg_grad": "#efebe1", "panel": "#ffffff", "panel_alt": "#f3f0e8",
        "border": "#dcd6c8", "text": "#171a21", "muted": "#525866", "accent": "#1e468a",
        "accent_2": "#0f7657", "warn": "#9a520c", "code_bg": "#f1ede4", "code_fg": "#1b2230",
        "btn_primary": "#1e468a", "btn_primary_hover": "#16366d", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "paper-dark", "scheme": "dark",
        "label": "Paper (Dark)",
        "bg": "#131519", "bg_grad": "#1b1f27", "panel": "#1a1d23", "panel_alt": "#22262f",
        "border": "#303644", "text": "#eceae4", "muted": "#a1a6b2", "accent": "#7ab0ff",
        "accent_2": "#42d39c", "warn": "#f2b950", "code_bg": "#101216", "code_fg": "#b8e3dd",
        "btn_primary": "#2655a4", "btn_primary_hover": "#3167c2", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "midnight", "scheme": "dark",
        "label": "Midnight (Dark)",
        "bg": "#0b0f17", "bg_grad": "#141e33", "panel": "#121826", "panel_alt": "#161f32",
        "border": "#26334d", "text": "#e6edf7", "muted": "#9aa8c4", "accent": "#6ea8fe",
        "accent_2": "#38d39f", "warn": "#f6bf4f", "code_bg": "#070b12", "code_fg": "#a5f3fc",
        "btn_primary": "#1d4ed8", "btn_primary_hover": "#2563eb", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "catppuccin-mocha", "scheme": "dark",
        "label": "Catppuccin Mocha",
        "bg": "#1e1e2e", "bg_grad": "#313244", "panel": "#181825", "panel_alt": "#242436",
        "border": "#45475a", "text": "#cdd6f4", "muted": "#a6adc8", "accent": "#89b4fa",
        "accent_2": "#a6e3a1", "warn": "#f9e2af", "code_bg": "#11111b", "code_fg": "#94e2d5",
        "btn_primary": "#3b5bdb", "btn_primary_hover": "#4c6ef5", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "tokyo-night", "scheme": "dark",
        "label": "Tokyo Night",
        "bg": "#1a1b26", "bg_grad": "#24283b", "panel": "#16161e", "panel_alt": "#1f2335",
        "border": "#2f354d", "text": "#c0caf5", "muted": "#9aa5ce", "accent": "#7dcfff",
        "accent_2": "#9ece6a", "warn": "#e0af68", "code_bg": "#101016", "code_fg": "#73daca",
        "btn_primary": "#3d59a1", "btn_primary_hover": "#5170c4", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "nord", "scheme": "dark",
        "label": "Nord",
        "bg": "#2e3440", "bg_grad": "#3b4252", "panel": "#272c36", "panel_alt": "#343b48",
        "border": "#4c566a", "text": "#eceff4", "muted": "#c5cddb", "accent": "#88c0d0",
        "accent_2": "#a3be8c", "warn": "#ebcb8b", "code_bg": "#21262e", "code_fg": "#8fbcbb",
        "btn_primary": "#5e81ac", "btn_primary_hover": "#4c6d96", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "gruvbox-dark", "scheme": "dark",
        "label": "Gruvbox Dark",
        "bg": "#1d2021", "bg_grad": "#282828", "panel": "#282828", "panel_alt": "#32302f",
        "border": "#504945", "text": "#ebdbb2", "muted": "#bdae93", "accent": "#83a598",
        "accent_2": "#b8bb26", "warn": "#fabd2f", "code_bg": "#141617", "code_fg": "#8ec07c",
        "btn_primary": "#458588", "btn_primary_hover": "#549c9f", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "dracula", "scheme": "dark",
        "label": "Dracula",
        "bg": "#282a36", "bg_grad": "#343746", "panel": "#21222c", "panel_alt": "#2c2e3b",
        "border": "#44475a", "text": "#f8f8f2", "muted": "#b4b9d6", "accent": "#8be9fd",
        "accent_2": "#50fa7b", "warn": "#f1fa8c", "code_bg": "#191a21", "code_fg": "#8be9fd",
        "btn_primary": "#6272a4", "btn_primary_hover": "#7486bd", "btn_primary_fg": "#ffffff",
    },
    {
        "id": "solarized-light", "scheme": "light",
        "label": "Solarized Light",
        "bg": "#fdf6e3", "bg_grad": "#eee8d5", "panel": "#fffcf2", "panel_alt": "#f3ecd8",
        "border": "#d6ceb9", "text": "#073642", "muted": "#586e75", "accent": "#1e6fa8",
        "accent_2": "#1f7a73", "warn": "#9c6d00", "code_bg": "#eee8d5", "code_fg": "#073642",
        "btn_primary": "#1e6fa8", "btn_primary_hover": "#165785", "btn_primary_fg": "#ffffff",
    },
]

FONT_TOKENS = (
    '--serif: "Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, Cambria, "Times New Roman", serif; '
    '--sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; '
    '--mono: ui-monospace, "SFMono-Regular", Menlo, Monaco, Consolas, "Liberation Mono", monospace;'
)


def _theme_css() -> str:
    rules = [f":root {{ {FONT_TOKENS} }}"]
    for theme in THEMES:
        selector = f':root[data-theme="{theme["id"]}"]'
        if theme["id"] == "paper-light":
            selector = f":root, {selector}"
        colors = [f"--{key.replace('_', '-')}: {value};" for key, value in theme.items()
                  if key not in {"id", "label", "scheme"}]
        declarations = " ".join([f"color-scheme: {theme['scheme']};", *colors])
        rules.append(f"{selector} {{ {declarations} }}")
        if theme["id"] == "paper-dark":
            rules.append(f"@media (prefers-color-scheme: dark) {{ :root:not([data-theme]) {{ {declarations} }} }}")
    return "\n".join(rules)


THEME_HEAD = f"""<script>
(() => {{
  let saved;
  try {{ saved = localStorage.getItem('{THEME_STORAGE_KEY}'); }} catch (_) {{}}
  const available = {json.dumps([theme["id"] for theme in THEMES])};
  const systemDefault = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'paper-dark' : 'paper-light';
  document.documentElement.dataset.theme = available.includes(saved) ? saved : systemDefault;
}})();
</script>
<style>{_theme_css()}</style>"""
