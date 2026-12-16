#!/usr/bin/env python3
"""Convert gpui-kit theme files into a VS Code color-theme extension,
which `winc plugin import-vscode` then turns into a Winc plugin.

Also reads Zed theme files (Zed themes are GPUI themes too).

Usage: python3 convert.py <themes folder> <output extension folder> [--name ... see --help]
"""
import json
import re
import shutil
import sys
from pathlib import Path

HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")


def first(src, *keys):
    """First valid color among keys in src."""
    for k in keys:
        v = src.get(k)
        if isinstance(v, str) and HEX.match(v.strip()):
            return v.strip()
    return None


def rgba(v):
    v = v.lstrip("#")
    if len(v) in (3, 4):
        v = "".join(ch * 2 for ch in v)
    r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
    a = int(v[6:8], 16) / 255 if len(v) == 8 else 1.0
    return r, g, b, a


def blend(fg, bg, amount):
    """Mix fg over opaque bg at `amount` (0..1), returning #RRGGBB."""
    fr, fg_, fb, _ = rgba(fg)
    br, bg_, bb, _ = rgba(bg)
    mix = lambda x, y: round(x * amount + y * (1 - amount))
    return "#{:02X}{:02X}{:02X}".format(mix(fr, br), mix(fg_, bg_), mix(fb, bb))


def selection_color(c, h, bg, dark):
    """An opaque selection color that stays visible on the editor background."""
    own = first(c, "selection.background")
    if own and rgba(own)[3] > 0.99:
        return own
    tint = first(c, "selection.background", "primary.background", "ring", "base.blue")
    if not (tint and bg):
        return own
    r, g, b, _ = rgba(tint)
    tint = "#{:02X}{:02X}{:02X}".format(r, g, b)
    start = 0.32 if dark else 0.25
    # Strengthen the tint until the selection stands out from the background.
    for amount in (start, 0.4, 0.5, 0.6):
        sel = blend(tint, bg, amount)
        if contrast(sel, bg) >= 1.3:
            return sel
    # Accent too close to the background: tint with the text color instead.
    fg = first(h, "editor.foreground") or first(c, "foreground")
    return blend(fg, bg, 0.22) if fg else sel


def luminance(v):
    r, g, b, _ = rgba(v)
    f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r / 255) + 0.7152 * f(g / 255) + 0.0722 * f(b / 255)


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ui_colors(c, h, dark):
    """Map gpui-kit `colors` + `highlight` to VS Code workbench colors."""
    bg = first(h, "editor.background") or first(c, "background")
    # Several themes set a pure black editor, but gpui apps show their gray
    # `background`; use that so Winc matches how the theme looks elsewhere.
    ui_bg = first(c, "background")
    if bg and bg.lower() in ("#000", "#000000", "#000000ff") and ui_bg and ui_bg.lower() not in ("#000", "#000000", "#000000ff"):
        bg = ui_bg
    fg = first(h, "editor.foreground") or first(c, "foreground")
    panel = first(c, "sidebar.background", "panel.background", "background")
    popover = first(c, "popover.background", "background")
    title = first(c, "title_bar.background", "background")
    status = first(c, "status_bar.background", "title_bar.background", "background")
    border = first(c, "border")
    primary = first(c, "primary.background")
    muted_fg = first(c, "muted.foreground")
    red = first(h, "error") or first(c, "danger.background", "base.red")
    yellow = first(h, "warning") or first(c, "warning.background", "base.yellow")
    blue = first(h, "info") or first(c, "info.background", "base.blue")

    m = {
        "editor.background": bg,
        "editor.foreground": fg,
        "foreground": first(c, "foreground"),
        "editor.lineHighlightBackground": first(h, "editor.active_line.background"),
        "editorLineNumber.foreground": first(h, "editor.line_number"),
        "editorLineNumber.activeForeground": first(h, "editor.active_line_number"),
        "editorWhitespace.foreground": first(h, "editor.invisible"),
        "editorCursor.foreground": first(c, "caret", "primary.background"),
        "editor.selectionBackground": selection_color(c, h, bg, dark),
        "selection.background": selection_color(c, h, bg, dark),
        "sideBar.background": panel,
        "sideBar.foreground": first(c, "sidebar.foreground", "foreground"),
        "sideBar.border": first(c, "sidebar.border", "border"),
        "activityBar.background": panel,
        "panel.background": first(c, "panel.background", "background"),
        "panel.border": border,
        "titleBar.activeBackground": title,
        "titleBar.activeForeground": first(c, "foreground"),
        "titleBar.border": first(c, "title_bar.border", "border"),
        "statusBar.background": status,
        "statusBar.foreground": first(c, "foreground"),
        "statusBar.border": first(c, "status_bar.border", "title_bar.border", "border"),
        "editorGroupHeader.tabsBackground": first(c, "tab_bar.background", "title_bar.background"),
        "tab.activeBackground": first(c, "tab.active.background", "background"),
        "tab.activeForeground": first(c, "tab.active.foreground", "foreground"),
        "tab.inactiveBackground": first(c, "tab.background", "tab_bar.background"),
        "tab.inactiveForeground": first(c, "tab.foreground", "muted.foreground"),
        "tab.unfocusedInactiveForeground": first(c, "tab.foreground", "muted.foreground"),
        "tab.activeBorderTop": primary,
        "tab.border": border,
        "quickInput.background": popover,
        "quickInput.foreground": first(c, "popover.foreground", "foreground"),
        "editorWidget.background": popover,
        "editorSuggestWidget.background": popover,
        "editorSuggestWidget.selectedBackground": first(c, "list.active.background"),
        "menu.background": popover,
        "menu.foreground": first(c, "popover.foreground", "foreground"),
        "focusBorder": first(c, "ring", "primary.background"),
        "contrastBorder": border,
        "widget.border": border,
        "input.background": bg,
        "input.border": first(c, "input.border", "border"),
        "input.placeholderForeground": muted_fg,
        "button.background": primary,
        "button.foreground": first(c, "primary.foreground"),
        "button.hoverBackground": first(c, "primary.hover.background", "primary.background"),
        "button.secondaryBackground": first(c, "secondary.background"),
        "button.secondaryForeground": first(c, "secondary.foreground"),
        "activityBarBadge.background": primary,
        "activityBarBadge.foreground": first(c, "primary.foreground"),
        "badge.background": primary,
        "badge.foreground": first(c, "primary.foreground"),
        "textLink.foreground": first(c, "link.foreground", "link", "primary.background"),
        "textLink.activeForeground": first(c, "link.active.foreground", "link.active", "link.foreground"),
        "descriptionForeground": muted_fg,
        "disabledForeground": muted_fg,
        "panelTitle.activeForeground": first(c, "foreground"),
        "panelTitle.inactiveForeground": muted_fg,
        "panelTitle.activeBorder": primary,
        "list.activeSelectionBackground": first(c, "list.active.background"),
        "list.inactiveSelectionBackground": first(c, "list.active.background"),
        "list.hoverBackground": first(c, "list.hover.background", "secondary.hover.background"),
        "list.focusOutline": first(c, "list.active.border", "ring"),
        "scrollbarSlider.background": first(c, "scrollbar.thumb.background"),
        "scrollbarSlider.hoverBackground": first(c, "scrollbar.thumb.hover.background", "scrollbar.thumb.background"),
        "errorForeground": red,
        "editorError.foreground": red,
        "list.errorForeground": red,
        "editorWarning.foreground": yellow,
        "list.warningForeground": yellow,
        "editorInfo.foreground": blue,
        "editorHint.foreground": first(h, "hint"),
        "gitDecoration.modifiedResourceForeground": first(h, "modified") or yellow,
        "gitDecoration.addedResourceForeground": first(h, "created") or first(c, "base.green"),
        "gitDecoration.untrackedResourceForeground": first(h, "created") or first(c, "base.green"),
        "gitDecoration.deletedResourceForeground": first(h, "deleted") or red,
        "gitDecoration.conflictingResourceForeground": first(h, "conflict") or red,
        "gitDecoration.ignoredResourceForeground": first(h, "ignored", "hidden") or muted_fg,
        "gitDecoration.renamedResourceForeground": first(h, "renamed"),
        "editorGutter.modifiedBackground": first(h, "modified") or yellow,
        "editorGutter.addedBackground": first(h, "created") or first(c, "base.green"),
        "editorGutter.deletedBackground": first(h, "deleted") or red,
        "terminal.background": bg,
        "terminal.foreground": fg,
    }
    # Terminal ANSI colors from gpui-kit's base palette.
    names = ["Red", "Green", "Yellow", "Blue", "Magenta", "Cyan"]
    for n in names:
        base = first(c, f"base.{n.lower()}")
        light = first(c, f"base.{n.lower()}.light")
        m[f"terminal.ansi{n}"] = base
        # .light is often translucent; only use it when opaque.
        m[f"terminal.ansiBright{n}"] = light if light and len(light) in (4, 7) else base
    m["terminal.ansiBlack"] = first(c, "muted.background", "secondary.background")
    m["terminal.ansiBrightBlack"] = muted_fg
    m["terminal.ansiWhite"] = first(c, "foreground")
    m["terminal.ansiBrightWhite"] = first(c, "foreground")
    return {k: v for k, v in m.items() if v}


# gpui-kit (tree-sitter style) syntax names -> TextMate scopes used by VS Code themes.
SCOPES = {
    "comment": ["comment", "punctuation.definition.comment"],
    "comment.doc": ["comment.block.documentation", "comment.line.documentation"],
    "comment.documentation": ["comment.block.documentation"],
    "string": ["string", "string.quoted"],
    "string.doc": ["string.quoted.docstring"],
    "string.escape": ["constant.character.escape"],
    "string.regex": ["string.regexp"],
    "string.regexp": ["string.regexp"],
    "string.special": ["string.other", "constant.other.placeholder"],
    "string.special.symbol": ["constant.other.symbol"],
    "string.special.url": ["string.other.link"],
    "string.special.path": ["string.other.path"],
    "character": ["constant.character"],
    "character.special": ["constant.character.escape"],
    "keyword": ["keyword", "keyword.control", "storage.type", "storage.modifier", "keyword.other"],
    "keyword.operator": ["keyword.operator.word", "keyword.operator.new"],
    "keyword.import": ["keyword.control.import", "keyword.control.from"],
    "keyword.export": ["keyword.control.export"],
    "keyword.return": ["keyword.control.return"],
    "keyword.conditional": ["keyword.control.conditional"],
    "keyword.repeat": ["keyword.control.loop", "keyword.control.repeat"],
    "keyword.exception": ["keyword.control.exception", "keyword.control.trycatch"],
    "keyword.function": ["storage.type.function", "keyword.function"],
    "keyword.type": ["storage.type.class", "storage.type.struct", "storage.type.enum"],
    "keyword.modifier": ["storage.modifier"],
    "keyword.coroutine": ["keyword.control.flow"],
    "keyword.directive": ["keyword.control.directive", "meta.preprocessor"],
    "preproc": ["meta.preprocessor", "keyword.control.directive"],
    "operator": ["keyword.operator"],
    "function": ["entity.name.function", "support.function", "meta.function-call"],
    "function.method": ["entity.name.function.member", "entity.name.function.method"],
    "function.call": ["meta.function-call entity.name.function"],
    "function.builtin": ["support.function.builtin", "support.function"],
    "function.macro": ["entity.name.function.macro", "support.function.macro", "entity.name.function.preprocessor"],
    "function.decorator": ["meta.decorator", "entity.name.function.decorator"],
    "constructor": ["entity.name.function.constructor", "meta.class.instance.constructor"],
    "type": ["entity.name.type", "support.type", "entity.name.class", "support.class", "entity.other.inherited-class"],
    "type.builtin": ["support.type.primitive", "storage.type.primitive", "support.type.builtin"],
    "type.interface": ["entity.name.type.interface"],
    "type.definition": ["entity.name.type.alias"],
    "enum": ["entity.name.type.enum"],
    "variant": ["variable.other.enummember", "entity.name.variant"],
    "constant": ["constant", "variable.other.constant", "support.constant"],
    "constant.builtin": ["constant.language", "support.constant.builtin"],
    "constant.macro": ["entity.name.constant.preprocessor"],
    "boolean": ["constant.language.boolean"],
    "number": ["constant.numeric"],
    "number.float": ["constant.numeric.float", "constant.numeric.decimal"],
    "float": ["constant.numeric.float"],
    "variable": ["variable", "meta.definition.variable"],
    "variable.parameter": ["variable.parameter"],
    "parameter": ["variable.parameter"],
    "variable.member": ["variable.other.member"],
    "variable.special": ["variable.language", "variable.language.this", "variable.language.self"],
    "variable.builtin": ["variable.language", "support.variable"],
    "property": [
        "variable.other.property",
        "variable.other.object.property",
        "support.type.property-name",
        "meta.object-literal.key",
        "entity.name.field",
    ],
    "field": ["entity.name.field"],
    "attribute": ["entity.other.attribute-name", "meta.attribute"],
    "tag": ["entity.name.tag"],
    "tag.attribute": ["entity.other.attribute-name"],
    "tag.delimiter": ["punctuation.definition.tag"],
    "tag.doctype": ["meta.tag.metadata.doctype"],
    "namespace": ["entity.name.namespace", "entity.name.module", "storage.modifier.import"],
    "module": ["entity.name.namespace", "entity.name.module"],
    "label": ["entity.name.label"],
    "punctuation": ["punctuation"],
    "punctuation.bracket": ["punctuation.section", "punctuation.brackets", "meta.brace"],
    "punctuation.delimiter": ["punctuation.separator", "punctuation.terminator"],
    "punctuation.special": ["punctuation.definition.template-expression", "punctuation.section.embedded"],
    "punctuation.list_marker": ["punctuation.definition.list.begin.markdown", "markup.list"],
    "punctuation.markup": ["punctuation.definition.markdown"],
    "embedded": ["meta.embedded", "source.embedded"],
    "title": ["markup.heading", "entity.name.section"],
    "emphasis": ["markup.italic"],
    "emphasis.strong": ["markup.bold"],
    "link_text": ["string.other.link.title", "string.other.link.description"],
    "link_uri": ["markup.underline.link"],
    "text.literal": ["markup.inline.raw", "markup.fenced_code", "markup.raw"],
    "text.code.span": ["markup.inline.raw"],
    "selector": ["entity.name.tag.css", "entity.other.attribute-name.class.css", "entity.other.attribute-name.id.css"],
    "selector.pseudo": ["entity.other.attribute-name.pseudo-class.css", "entity.other.attribute-name.pseudo-element.css"],
    "diff.plus": ["markup.inserted"],
    "diff.minus": ["markup.deleted"],
}


def token_colors(syntax):
    rules = []
    # Apply generic names first so specific ones override them.
    for name in sorted(syntax, key=lambda k: k.count(".")):
        style = syntax[name]
        scopes = SCOPES.get(name)
        if not scopes or not isinstance(style, dict):
            continue
        settings = {}
        color = style.get("color")
        if isinstance(color, str) and HEX.match(color):
            settings["foreground"] = color
        fs = []
        if style.get("font_style") in ("italic", "oblique"):
            fs.append("italic")
        w = style.get("font_weight")
        if isinstance(w, (int, float)) and w >= 600 or w in ("bold", "semibold"):
            fs.append("bold")
        if fs:
            settings["fontStyle"] = " ".join(fs)
        if settings:
            rules.append({"name": name, "scope": scopes, "settings": settings})
    return rules


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# Zed theme `style` keys -> gpui-kit `colors` keys (Zed themes are also GPUI themes).
ZED_COLORS = {
    "background": ["background"],
    "foreground": ["text"],
    "border": ["border"],
    "input.border": ["border", "border.variant"],
    "muted.foreground": ["text.muted"],
    "muted.background": ["surface.background", "element.background"],
    "panel.background": ["panel.background"],
    "popover.background": ["elevated_surface.background"],
    "popover.foreground": ["text"],
    "title_bar.background": ["title_bar.background"],
    "title_bar.border": ["border"],
    "status_bar.background": ["status_bar.background"],
    "tab_bar.background": ["tab_bar.background"],
    "tab.active.background": ["tab.active_background"],
    "tab.background": ["tab.inactive_background"],
    "tab.active.foreground": ["text"],
    "tab.foreground": ["text.muted"],
    "primary.background": ["text.accent"],
    "primary.foreground": ["background"],
    "secondary.background": ["element.background"],
    "secondary.foreground": ["text"],
    "ring": ["border.focused", "text.accent"],
    "link.foreground": ["text.accent"],
    "list.active.background": ["element.selected", "ghost_element.selected"],
    "list.hover.background": ["element.hover", "ghost_element.hover"],
    "scrollbar.thumb.background": ["scrollbar.thumb.background"],
    "scrollbar.thumb.hover.background": ["scrollbar.thumb.hover_background"],
}
ZED_HIGHLIGHT = [
    "editor.background", "editor.foreground", "editor.active_line.background",
    "editor.line_number", "editor.active_line_number", "editor.invisible",
    "error", "warning", "info", "hint", "modified", "created", "deleted",
    "conflict", "ignored", "hidden", "renamed",
]
ANSI = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]


def from_zed(t):
    """Normalise a Zed theme into gpui-kit (colors, highlight, mode, terminal)."""
    st = t.get("style", {})
    c = {}
    for key, sources in ZED_COLORS.items():
        v = first(st, *sources)
        if v:
            c[key] = v
    player = (st.get("players") or [{}])[0]
    if first(player, "cursor"):
        c["caret"] = player["cursor"]
    if first(player, "selection"):
        c["selection.background"] = player["selection"]
    h = {k: st[k] for k in ZED_HIGHLIGHT if first(st, k)}
    h["syntax"] = st.get("syntax", {})
    term = {}
    for n in ANSI:
        cap = n.capitalize()
        term[f"terminal.ansi{cap}"] = first(st, f"terminal.ansi.{n}")
        term[f"terminal.ansiBright{cap}"] = first(st, f"terminal.ansi.bright_{n}")
    term["terminal.background"] = first(st, "terminal.background")
    term["terminal.foreground"] = first(st, "terminal.foreground", "text")
    mode = "light" if t.get("appearance") == "light" else "dark"
    return c, h, mode, {k: v for k, v in term.items() if v}


def main(src, out, pkg_name, display, publisher, version, license_id, source_desc):
    src, out = Path(src), Path(out)
    if out.exists():
        shutil.rmtree(out)
    (out / "themes").mkdir(parents=True)
    contributed = []
    for f in sorted(src.glob("*.json")):
        data = json.loads(f.read_text())
        family_author = data.get("author")
        for t in data.get("themes", []):
            name = t["name"]
            if "style" in t:  # Zed theme
                c, h, mode, extra = from_zed(t)
            else:  # gpui-kit theme
                c, h = t.get("colors", {}), t.get("highlight", {})
                mode, extra = t.get("mode", "dark"), {}
            colors = ui_colors(c, h, mode != "light")
            colors.update(extra)
            theme = {
                "$schema": "vscode://schemas/color-theme",
                "name": name,
                "type": "light" if mode == "light" else "dark",
                "colors": colors,
                "tokenColors": token_colors(h.get("syntax", {})),
            }
            if family_author:
                theme["author"] = family_author
            rel = f"themes/{slug(name)}.json"
            (out / rel).write_text(json.dumps(theme, indent=2) + "\n")
            contributed.append({
                "label": name,
                "uiTheme": "vs" if mode == "light" else "vs-dark",
                "path": "./" + rel,
            })
    pkg = {
        "name": pkg_name,
        "displayName": display,
        "description": f"{len(contributed)} color themes {source_desc}, converted for Winc.",
        "publisher": publisher,
        "version": version,
        "engines": {"vscode": "^1.60.0"},
        "categories": ["Themes"],
        "contributes": {"themes": contributed},
    }
    if license_id:
        pkg["license"] = license_id
    (out / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")
    lic = src / "LICENSE"
    if lic.exists():
        shutil.copy(lic, out / "LICENSE")
    print(f"{len(contributed)} themes written to {out}")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Convert gpui-kit or Zed themes for Winc.")
    ap.add_argument("src", help="folder of gpui-kit or Zed theme .json files")
    ap.add_argument("out", help="output VS Code extension folder")
    ap.add_argument("--name", default="gpui-kit-themes")
    ap.add_argument("--display", default="gpui-kit Themes")
    ap.add_argument("--publisher", default="gpui-kit")
    ap.add_argument("--version", default="0.13.1")
    ap.add_argument("--license", default="Apache-2.0")
    ap.add_argument("--source", default="from gpui-kit (Longbridge)")
    a = ap.parse_args()
    main(a.src, a.out, a.name, a.display, a.publisher, a.version, a.license, a.source)
