"""Entry point for componentize-py: registers the implementation of the `guest` interface."""

from wit.exports.ha_desktop.plugin_v0_2.guest import guest

from quick_toggle.plugin import QuickToggle

_plugin = QuickToggle()


@guest
class Guest:
    def describe(self):
        return _plugin.describe()

    def init(self, settings):
        _plugin.init(settings)

    def on_event(self, event):
        _plugin.on_event(event)

    def on_ui_action(self, action):
        _plugin.on_ui_action(action)

    def shutdown(self):
        pass
