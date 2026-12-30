"""Colours for text editors: Kate (and KWrite), and VS Code."""

from __future__ import annotations

import functools
import json
from dataclasses import dataclass

from default_themes.colour import BLACK, WHITE, contrast, is_dark, legible, mix
from retheme.jsonc import short
from default_themes.theme import Font, Theme, ansi_colours

#: The settings files of VS Code and of the free builds of it
CODE = tuple(f"{name}/User/settings.json" for name in ("Code", "VSCodium", "Code - OSS"))


@dataclass(frozen=True)
class Ink:
    colour: str
    bold: bool = False
    underline: bool = False


@functools.cache
def _syntax(theme_id: str) -> dict[str, Ink]:
    from default_themes.theme import themes

    t = themes()[theme_id]
    back = t.paper
    red, green, yellow, blue, magenta, cyan = (
        legible(c, back, t.least) for c in ansi_colours(t)[9 if is_dark(back) else 1:][:6])  # fmt: skip
    text = legible(t.text, back, 7)
    strong = legible(mix(t.text, WHITE if is_dark(back) else BLACK, 0.7), back, 7)
    dim = legible(mix(text, back, 0.45), back, t.least)
    return {
        "Normal": Ink(text), "Keyword": Ink(strong, bold=True), "ControlFlow": Ink(strong, bold=True),
        "Operator": Ink(text), "Function": Ink(blue), "BuiltIn": Ink(cyan), "Extension": Ink(cyan),
        "Variable": Ink(cyan), "DataType": Ink(blue), "Attribute": Ink(blue), "Import": Ink(green),
        "String": Ink(green), "Char": Ink(green), "VerbatimString": Ink(green),
        "SpecialString": Ink(green), "SpecialChar": Ink(magenta), "DecVal": Ink(magenta),
        "BaseN": Ink(magenta), "Float": Ink(magenta), "Constant": Ink(magenta),
        "Preprocessor": Ink(yellow), "Annotation": Ink(yellow), "Comment": Ink(dim),
        "Documentation": Ink(dim), "CommentVar": Ink(dim, bold=True), "RegionMarker": Ink(blue),
        "Information": Ink(blue), "Warning": Ink(yellow), "Alert": Ink(red, bold=True),
        "Error": Ink(red, underline=True), "Others": Ink(green),
    }  # fmt: skip


def syntax(t: Theme) -> dict[str, Ink]:
    """The kinds of text in code, by KDE's names."""
    return _syntax(t.id)


def selection(t: Theme) -> tuple[str, str]:
    """Selected text's background and colour. (Kate finds a theme by the desktop's own
    background and highlight.)"""
    return t.highlight, legible(t.highlight_text, t.highlight, 4.5)


# ------------------------------------------------------------------ Kate


def kate(t: Theme) -> str:
    """A colour theme for KDE's text editor component."""
    back = t.paper
    chosen, over = selection(t)
    line, faint = mix(back, t.text, 0.07), mix(back, t.text, 0.25)
    bad, good, note = (legible(mix(c, back, 0.2), back, 3) for c in (
        t.states["bad"], t.states["good"], t.states["warn"]))  # fmt: skip
    ink = syntax(t)
    styles = {}
    for name, i in ink.items():
        styles[name] = {"text-color": i.colour, "selected-text-color": over,
                        "bold": i.bold, "underline": i.underline}  # fmt: skip
    editor = {
        "BackgroundColor": back, "TextSelection": chosen, "CurrentLine": line,
        "CodeFolding": mix(back, t.accent, 0.3), "BracketMatching": mix(back, t.accent, 0.25),
        "IconBorder": mix(back, t.text, 0.05), "IndentationLine": faint, "LineNumbers":
        legible(mix(t.text, back, 0.5), back, 3), "CurrentLineNumber": ink["Normal"].colour,
        "MarkBookmark": t.accent, "MarkBreakpointActive": bad, "MarkBreakpointReached": note,
        "MarkBreakpointDisabled": faint, "MarkExecution": faint, "MarkWarning": note,
        "MarkError": bad, "ModifiedLines": note, "SavedLines": good,
        "ReplaceHighlight": mix(back, good, 0.45), "SearchHighlight": mix(back, note, 0.45),
        "Separator": faint, "SpellChecking": bad, "TabMarker": faint,
        "TemplateBackground": line, "TemplatePlaceholder": mix(back, good, 0.25),
        "TemplateFocusedPlaceholder": mix(back, good, 0.4),
        "TemplateReadOnlyPlaceholder": mix(back, bad, 0.2), "WordWrapMarker": line,
    }  # fmt: skip
    about = {"copyright": ["The retheme authors"], "license": "SPDX-License-Identifier: MIT",
             "name": t.asset, "revision": 1}  # fmt: skip
    return json.dumps({"metadata": about, "text-styles": styles, "custom-styles": {},
                       "editor-colors": editor}, indent=1) + "\n"  # fmt: skip


def kate_settings(t: Theme) -> dict[str, dict[str, str]]:
    # "Auto": the theme that has the desktop's colours, so that open windows follow. Without a
    # font of its own, the text has the desktop's font for code.
    # NeXTSTEP's lists are grey and its documents white, so there Kate takes Breeze's light one. "false" would give it
    # ours, but then windows that are open keep that when another theme is loaded.
    return {"KTextEditor Renderer": {"Auto Color Theme Selection": "true", "Color Theme": t.asset}}


# ------------------------------------------------------------------ VS Code

_SCOPES = {
    "Keyword": "keyword, storage, keyword.control",
    "Operator": "keyword.operator, punctuation",
    "Function": "entity.name.function, support.function, meta.function-call",
    "BuiltIn": "support, variable.language, entity.name.tag",
    "Variable": "variable.other.member, variable.other.property, support.variable, "
                "meta.object-literal.key, support.type.property-name",
    "DataType": "entity.name.type, entity.name.class, entity.other.inherited-class, support.type, "
                "support.class, storage.type.primitive, entity.name.namespace",
    "Attribute": "entity.other.attribute-name",
    "String": "string, markup.inline.raw, markup.inserted",
    "SpecialChar": "constant.character.escape, string.regexp",
    "DecVal": "constant.numeric, constant.language, constant.other, constant.character",
    "Preprocessor": "meta.preprocessor, keyword.control.directive, keyword.other.unit",
    "Annotation": "meta.decorator, entity.name.function.decorator, punctuation.decorator",
    "Comment": "comment, punctuation.definition.comment",
    "RegionMarker": "markup.heading, entity.name.section",
    "Error": "invalid, markup.deleted",
    "Normal": "variable, variable.other, source, text",
}  # fmt: skip


def code(t: Theme) -> dict[str, str]:
    """VS Code's settings for the theme's colours and font, as JSON. They are tied to the base
    theme below, so they do not get in the way of another one chosen in VS Code."""
    dark = is_dark(t.paper)
    base = "Visual Studio Dark" if dark else "Visual Studio Light"
    rules = []
    ink = syntax(t)
    # what is more general first
    for name in ("Normal", *(n for n in _SCOPES if n != "Normal")):
        i = ink[name]
        style = " ".join(["bold"] * i.bold + ["underline"] * i.underline)
        rules.append({"scope": _SCOPES[name].split(", "),
                      "settings": {"foreground": i.colour, "fontStyle": style}})  # fmt: skip
    ui = {k: v for k, v in _workbench(t).items() if v}
    size = _pixels(t.recipe.mono)
    if size < 16 and not t.recipe.mono.pixels:  # it is read from further away than a terminal: its own size is 14
        size = max(15, size + 1)
    return {
        "workbench.colorTheme": short(base),
        "workbench.colorCustomizations": short({f"[{base}]": ui}),
        "editor.tokenColorCustomizations": short({f"[{base}]": {"textMateRules": rules}}),
        "editor.semanticTokenColorCustomizations": short({f"[{base}]": {"enabled": False}}),
        "editor.fontFamily": short(f"'{t.recipe.mono.family}', monospace"),
        "editor.fontSize": short(size), "terminal.integrated.fontSize": short(size),
    }


def _pixels(font: Font) -> int:
    return font.pixels or round(font.points * 96 / 72)


def _workbench(t: Theme) -> dict[str, str]:
    back, text = t.paper, legible(t.text, t.paper, 7)
    chosen, over = selection(t)
    side, side_text = t.bg, legible(t.text, t.bg, 4.5)
    bar, bar_text = t.bar, legible(t.text, t.bar, 4.5)
    popup, popup_text = t.popup, legible(t.text, t.popup, 4.5)
    button, button_text = t.button, legible(t.text, t.button, 4.5)
    field, field_text = t.frame, legible(t.text, t.frame, 4.5)
    line = t.border if contrast(t.border, side) >= 1.3 else mix(side, side_text, 0.4)
    hover = mix(side, side_text, 0.14)
    dim = legible(mix(side_text, side, 0.35), side, 4)
    accent = legible(t.accent, side, 3)
    head, head_text = t.title, legible(t.title_text, t.title, 4.5)
    off, off_text = t.caption, legible(t.caption_text, t.caption, 3.5)
    ansi = ansi_colours(t)
    names = [f"{b}{n}" for b in ("", "Bright") for n in (
        "Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White")]  # fmt: skip
    from default_themes.theme import terminal_colours

    shell, shell_text = terminal_colours(t)
    return {
        "foreground": side_text, "descriptionForeground": dim, "icon.foreground": side_text,
        "focusBorder": accent, "widget.border": line, "widget.shadow": "#00000000",
        "selection.background": chosen, "textLink.foreground": accent,
        "progressBar.background": accent, "sash.hoverBorder": accent,
        # the text
        "editor.background": back, "editor.foreground": text,
        "editor.selectionBackground": chosen, "editor.selectionForeground": over,
        "editor.inactiveSelectionBackground": mix(back, chosen, 0.4),
        "editor.lineHighlightBackground": mix(back, t.text, 0.07),
        "editor.lineHighlightBorder": "#00000000",
        "editor.findMatchBackground": mix(back, t.accent, 0.5),
        "editor.findMatchHighlightBackground": mix(back, t.accent, 0.25) + "c0",
        "editorCursor.foreground": text,
        "editorLineNumber.foreground": legible(mix(t.text, back, 0.5), back, 3),
        "editorLineNumber.activeForeground": text,
        "editorIndentGuide.background1": mix(back, t.text, 0.15),
        "editorIndentGuide.activeBackground1": mix(back, t.text, 0.35),
        "editorWhitespace.foreground": mix(back, t.text, 0.25),
        "editorBracketMatch.background": mix(back, t.accent, 0.3),
        "editorBracketMatch.border": accent, "editorGutter.background": back,
        # what lies on top of it
        "editorWidget.background": popup, "editorWidget.foreground": popup_text,
        "editorWidget.border": line, "editorHoverWidget.background": popup,
        "editorHoverWidget.foreground": popup_text, "editorHoverWidget.border": line,
        "editorSuggestWidget.background": popup, "editorSuggestWidget.foreground": popup_text,
        "editorSuggestWidget.border": line, "editorSuggestWidget.selectedBackground": chosen,
        "editorSuggestWidget.selectedForeground": over,
        "quickInput.background": popup, "quickInput.foreground": popup_text,
        "quickInputList.focusBackground": chosen, "quickInputList.focusForeground": over,
        "notifications.background": popup, "notifications.foreground": popup_text,
        "notifications.border": line, "menu.background": popup, "menu.foreground": popup_text,
        "menu.selectionBackground": chosen, "menu.selectionForeground": over,
        "menu.border": line, "menu.separatorBackground": line,
        "menubar.selectionBackground": chosen, "menubar.selectionForeground": over,
        # around it
        "titleBar.activeBackground": head, "titleBar.activeForeground": head_text,
        "titleBar.inactiveBackground": off, "titleBar.inactiveForeground": off_text,
        "titleBar.border": line, "commandCenter.foreground": head_text,
        "commandCenter.background": "#00000000", "commandCenter.border": head_text,
        "activityBar.background": bar, "activityBar.foreground": bar_text,
        "activityBar.inactiveForeground": legible(mix(bar_text, bar, 0.35), bar, 3),
        "activityBar.activeBorder": legible(t.accent, bar, 3), "activityBar.border": line,
        "activityBarBadge.background": chosen, "activityBarBadge.foreground": over,
        "sideBar.background": side, "sideBar.foreground": side_text, "sideBar.border": line,
        "sideBarTitle.foreground": side_text, "sideBarSectionHeader.background": bar,
        "sideBarSectionHeader.foreground": bar_text, "sideBarSectionHeader.border": line,
        "statusBar.background": bar, "statusBar.foreground": bar_text, "statusBar.border": line,
        "statusBar.noFolderBackground": bar, "statusBar.noFolderForeground": bar_text,
        "statusBarItem.remoteBackground": chosen, "statusBarItem.remoteForeground": over,
        "statusBarItem.hoverBackground": mix(bar, bar_text, 0.2),
        "statusBarItem.hoverForeground": bar_text,
        "panel.background": side, "panel.border": line, "panelTitle.activeForeground": side_text,
        "panelTitle.inactiveForeground": dim, "panelTitle.activeBorder": accent,
        "editorGroupHeader.tabsBackground": side, "editorGroupHeader.tabsBorder": line,
        "editorGroup.border": line, "tab.activeBackground": back, "tab.activeForeground": text,
        "tab.activeBorderTop": legible(t.accent, back, 2), "tab.border": line,
        "tab.inactiveBackground": side, "tab.inactiveForeground": dim,
        "tab.hoverBackground": hover, "breadcrumb.background": back,
        "breadcrumb.foreground": legible(mix(text, back, 0.35), back, 4),
        # parts of dialogs
        "list.activeSelectionBackground": chosen, "list.activeSelectionForeground": over,
        "list.focusBackground": chosen, "list.focusForeground": over,
        "list.inactiveSelectionBackground": mix(side, side_text, 0.2),
        "list.inactiveSelectionForeground": side_text, "list.hoverBackground": hover,
        "list.hoverForeground": side_text, "list.highlightForeground": accent,
        "list.focusHighlightForeground": over,
        "input.background": field, "input.foreground": field_text, "input.border": line,
        "input.placeholderForeground": legible(mix(field_text, field, 0.4), field, 3),
        "inputOption.activeBackground": chosen, "inputOption.activeForeground": over,
        "dropdown.background": field, "dropdown.foreground": field_text,
        "dropdown.listBackground": popup, "dropdown.border": line,
        "checkbox.background": field, "checkbox.foreground": field_text, "checkbox.border": line,
        "button.background": chosen, "button.foreground": over,
        "button.hoverBackground": mix(chosen, over, 0.15), "button.border": line,
        "button.secondaryBackground": button, "button.secondaryForeground": button_text,
        "button.secondaryHoverBackground": mix(button, button_text, 0.15),
        "badge.background": chosen, "badge.foreground": over,
        "keybindingLabel.foreground": popup_text,
        "scrollbarSlider.background": mix(back, t.text, 0.3) + "a0",
        "scrollbarSlider.hoverBackground": mix(back, t.text, 0.45) + "c0",
        "scrollbarSlider.activeBackground": mix(back, t.text, 0.6) + "c0",
        # the terminal
        "terminal.background": shell, "terminal.foreground": shell_text,
        "terminalCursor.foreground": shell_text, "terminal.selectionBackground":
        mix(shell, shell_text, 0.35), **{f"terminal.ansi{n}": c for n, c in zip(names, ansi, strict=True)},
    }  # fmt: skip
