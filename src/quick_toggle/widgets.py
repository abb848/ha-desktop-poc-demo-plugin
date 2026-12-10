"""Widgets the plugin can show. The POC has one type, `EntityToggle`; the structure is meant to grow
into a widgets plugin (several entities, more widget types) without a rewrite: each widget renders
itself to page widgets, says which entities it shows, and handles its own actions.
"""

from __future__ import annotations

import json

from wit.imports.ha_desktop.plugin_v0_2 import host
from wit.imports.ha_desktop.plugin_v0_2.types import (
    Error_Failed,
    Error_NotConnected,
    Error_NotFound,
    Error_PermissionDenied,
    Toggle,
    Widget_Note,
    Widget_Toggle,
    Widget_Value,
)
from componentize_py_types import Err


def describe_error(e: object) -> str:
    if isinstance(e, Error_PermissionDenied):
        return f"not allowed: {e.value}"
    if isinstance(e, Error_NotFound):
        return "not found in Home Assistant"
    if isinstance(e, Error_NotConnected):
        return "Home Assistant is not connected"
    if isinstance(e, Error_Failed):
        return f"failed: {e.value}"
    return str(e)


class Widget:
    """Base class: one item on the plugin's page."""

    #: Unique within the page; used as the prefix of widget ids for actions.
    key: str = ""

    def entities(self) -> list[str]:
        """Entity ids this widget shows (it is re-rendered when they change)."""
        return []

    def render(self) -> list:
        """Page widgets (wit `widget` values) for this item."""
        raise NotImplementedError

    def on_toggled(self, widget_id: str, on: bool) -> str | None:
        """Handle a toggle on this widget. Returns a message to show, if any."""
        return None

    def on_pressed(self, widget_id: str) -> str | None:
        return None


class EntityToggle(Widget):
    """Shows an entity's state and a toggle that runs `homeassistant.toggle` on it."""

    def __init__(self, entity_id: str):
        self.entity_id = entity_id
        self.key = f"toggle:{entity_id}"

    def entities(self) -> list[str]:
        return [self.entity_id]

    def render(self) -> list:
        try:
            st = host.get_state(self.entity_id)
        except Err as e:
            return [Widget_Value((self.entity_id, describe_error(e.value)))]
        try:
            name = json.loads(st.attributes_json).get("friendly_name") or self.entity_id
        except ValueError:
            name = self.entity_id
        on = st.state == "on"
        can_toggle = st.state in ("on", "off")
        out = [
            Widget_Value((name, st.state)),
            Widget_Toggle(Toggle(id=self.key, label=f"Turn {name} {'off' if on else 'on'}", on=on, enabled=can_toggle)),
        ]
        if not can_toggle:
            out.append(Widget_Note(f"{self.entity_id} can't be toggled while it is {st.state}."))
        return out

    def on_toggled(self, widget_id: str, on: bool) -> str | None:
        if widget_id != self.key:
            return None
        try:
            host.call_service("homeassistant", "toggle", self.entity_id, "{}")
            return None
        except Err as e:
            return describe_error(e.value)
