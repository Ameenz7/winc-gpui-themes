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

## Convert a Zed theme

Zed themes are GPUI themes too, so the same converter turns any [Zed](https://zed.dev) theme into a Winc plugin. You need Python 3 and Winc 0.3.601 or later on your `PATH`; nothing else has to be installed.

```sh
git clone https://github.com/ameenz7/winc-gpui-themes
winc-gpui-themes/tools/zed2winc.sh path/to/my-theme.json
```

This writes a plugin folder named after the theme (`./my-theme`) and an installable `my-theme-1.0.0.zip` next to it. In Winc, choose **Settings > Plugins > Add plugin > Choose ZIP Archive** and pick the zip. Every variant in the file (for example a light and a dark one) becomes its own theme.

The input can also be a folder of Zed theme files, such as the `themes/` folder of a Zed theme extension; they all go into one plugin. Options:

| Option | Default |
| --- | --- |
| `-o folder` | the theme's name, in the current folder |
| `--name id` | the theme's name in lower case, e.g. `one` |
| `--display "Name"` | the theme's `name` |
| `--publisher id` | the theme's `author`, e.g. `zed-industries` |
| `--version x.y.z` | `1.0.0` |
| `--license SPDX-id` | none |

The plugin ID is `publisher.id`. The script refuses to write into an existing folder that isn't a plugin folder.

**Supported:** Zed theme files using schema `v0.1.0` and `v0.2.0` (the current one); for other versions the script warns and still tries. Interface, editor, git, diagnostic, terminal and syntax colors are mapped. As with the gpui-kit themes, Zed's finer syntax categories fall back to Winc's eight, and settings Winc has no equivalent for are dropped: italic and bold syntax styles (Winc's importer skips them), players other than the first, and `background.appearance`.

Check the original theme's license before you publish a conversion of it.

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


## License

- The themes in `gpui-kit-themes/themes` and `sources/gpui-kit` come from gpui-kit, Copyright 2024 - 2026 Longbridge, under the [Apache License 2.0](gpui-kit-themes/LICENSE). The converted files are modified versions; see [NOTICE](NOTICE).
- The tools in `tools/` are under the [MIT License](LICENSE).
