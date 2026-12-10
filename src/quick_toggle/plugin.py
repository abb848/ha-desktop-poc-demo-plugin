"""Quick toggle (demo): a settings field to choose an entity, and a page with its state and a toggle."""

from __future__ import annotations

from wit.imports.ha_desktop.plugin_v0_2 import host
from wit.imports.ha_desktop.plugin_v0_2.types import (
    Event_Connection,
    Event_StateChanged,
    LogLevel,
    Page,
    PluginInfo,
    SettingField,
    SettingKind_Entity,
    UiAction_Pressed,
    UiAction_Toggled,
    Widget_Heading,
    Widget_Note,
    Widget_Text,
)
from componentize_py_types import Err

from .widgets import EntityToggle, Widget, describe_error

PAGE_ID = "main"
TOGGLE_DOMAINS = ["light", "switch", "input_boolean", "fan"]


class QuickToggle:
    def __init__(self) -> None:
        self.widgets: list[Widget] = []
        self.message: str | None = None

    def describe(self) -> PluginInfo:
        return PluginInfo(
            settings=[
                SettingField(
                    key="entity",
                    label="Entity to show and toggle",
                    kind=SettingKind_Entity(TOGGLE_DOMAINS),
                    default_value="",
                )
            ]
        )

    def init(self, settings: list[tuple[str, str]]) -> None:
        values = dict(settings)
        entity = values.get("entity", "").strip()
        # One widget for now; a widgets plugin would build this list from several settings.
        self.widgets = [EntityToggle(entity)] if entity else []
        self.message = None
        self.render()

    def render(self) -> None:
        widgets: list = [Widget_Heading("Quick toggle")]
        if not self.widgets:
            widgets.append(Widget_Text("Choose an entity in this plugin's settings (Plugins page)."))
        for w in self.widgets:
            widgets.extend(w.render())
        if self.message:
            widgets.append(Widget_Note(self.message))
        try:
            host.set_page(Page(id=PAGE_ID, title="Quick toggle", widgets=widgets))
        except Err as e:
            host.log(LogLevel.ERROR, f"set-page: {describe_error(e.value)}")

    def on_event(self, event: object) -> None:
        if isinstance(event, Event_Connection):
            # Entity states are only available once HA is connected.
            self.render()
        elif isinstance(event, Event_StateChanged):
            changed = event.value.entity_id
            if any(changed in w.entities() for w in self.widgets):
                self.render()

    def on_ui_action(self, action: object) -> None:
        if isinstance(action, UiAction_Toggled):
            _page, widget_id, on = action.value
            for w in self.widgets:
                msg = w.on_toggled(widget_id, on)
                if msg:
                    self.message = msg
        elif isinstance(action, UiAction_Pressed):
            _page, widget_id = action.value
            for w in self.widgets:
                msg = w.on_pressed(widget_id)
                if msg:
                    self.message = msg
        self.render()
