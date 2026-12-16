# gpui-kit Themes for Winc

36 color themes for the [Winc](https://winc.si) code editor, converted from the theme set that ships with [gpui-kit](https://github.com/longbridge/gpui-kit) (Longbridge). If you use GPUI apps built on gpui-kit, Winc can now look the same.

![Preview of every theme](previews/themes.png)

This is an unofficial conversion. It is not made or endorsed by Longbridge or by the Winc team.

## Install

1. In Winc, open **Settings > Plugins**.
2. Choose **Add plugin > Install from Git URL** and enter
   `https://github.com/ameenz7/winc-gpui-themes`
3. Pick a theme under **Settings > Appearance**. Light themes are listed under **Light Theme** and dark ones under **Dark Theme**; with the color mode set to **Auto**, Winc follows the system.

You can also download the repository as a `.zip` and choose **Add plugin > Choose ZIP Archive**.

Requires Winc 0.3.601 or later.

## Themes

25 dark and 11 light.

| Family | Themes |
| --- | --- |
| Adventure | Adventure, Adventure Time |
| Alduin | Alduin |
| Asciinema | Asciinema |
| Aurora | Aurora Light |
| Ayu | Ayu Light, Ayu Dark |
| Catppuccin | Latte, Frappe, Macchiato, Mocha |
| Everforest | Everforest Light, Everforest Dark |
| Fahrenheit | Fahrenheit |
| Flexoki | Flexoki Light, Flexoki Dark |
| Gruvbox | Gruvbox Light, Gruvbox Dark |
| Harper | Harper |
| Hybrid | Hybrid Light, Hybrid Dark |
| Jellybeans | Jellybeans |
| Kibble | Kibble |
| macOS Classic | macOS Classic Light, macOS Classic Dark |
| Mellifluous | Mellifluous Light, Mellifluous Dark |
| Molokai | Molokai Light, Molokai Dark |
| Solarized | Solarized Light, Solarized Dark |
| Spaceduck | Spaceduck |
| Tokyo | Tokyo Night, Tokyo Storm, Tokyo Moon |
| Twilight | Twilight |

## How the conversion works

gpui-kit themes describe interface colors (panels, tabs, title bar), editor colors and tree-sitter syntax colors. `tools/convert.py` maps them to a VS Code color theme, and Winc's own `winc plugin import-vscode` turns that into Winc's theme format. Using Winc's importer keeps the result in step with what Winc expects.

A few choices made along the way:

- **Syntax colors.** Winc has fewer syntax categories than gpui-kit (keyword, type, string, number, comment, function, decorator and property), so finer distinctions such as parameters or punctuation fall back to the nearest category.
- **Editor background.** Some themes set a pure black editor background while gpui-kit apps show the theme's gray `background`. Those themes use the gray here, so Winc matches how they look in GPUI apps. Fahrenheit is black throughout and stays black.
- **Selection.** Most gpui-kit themes define no text selection color. One is derived from the theme's accent color and checked so it stands out from the background while text on it stays readable.

## Building

The theme files in `sources/gpui-kit` are copied unchanged from gpui-kit 0.13.0. To rebuild the plugin you need Python 3 and Winc on your `PATH`:

```sh
tools/build.sh          # regenerate gpui-kit-themes/
tools/build.sh --zip    # also pack a .zip into dist/
```

`tools/convert.py` also reads [Zed](https://zed.dev) theme files, since Zed themes are GPUI themes too. To convert a Zed theme for your own use:

```sh
python3 tools/convert.py path/to/zed-themes out/vscode-ext --name my-theme --display "My Theme" --publisher me --version 1.0.0 --license "" --source "from My Theme"
winc plugin import-vscode out/vscode-ext -o out/plugin
```

Check a theme's license before you publish a conversion of it.

## License

- The themes in `gpui-kit-themes/themes` and `sources/gpui-kit` come from gpui-kit, Copyright 2024 - 2026 Longbridge, under the [Apache License 2.0](gpui-kit-themes/LICENSE). The converted files are modified versions; see [NOTICE](NOTICE).
- The tools in `tools/` are under the [MIT License](LICENSE).
