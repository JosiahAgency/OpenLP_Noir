# -*- coding: utf-8 -*-

##########################################################################
# OpenLP - Open Source Lyrics Projection                                 #
# ---------------------------------------------------------------------- #
# Copyright (c) 2008 OpenLP Developers                                   #
# ---------------------------------------------------------------------- #
# This program is free software: you can redistribute it and/or modify   #
# it under the terms of the GNU General Public License as published by   #
# the Free Software Foundation, either version 3 of the License, or      #
# (at your option) any later version.                                    #
#                                                                        #
# This program is distributed in the hope that it will be useful,        #
# but WITHOUT ANY WARRANTY; without even the implied warranty of         #
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the          #
# GNU General Public License for more details.                           #
#                                                                        #
# You should have received a copy of the GNU General Public License      #
# along with this program.  If not, see <https://www.gnu.org/licenses/>. #
##########################################################################
"""
Group of display windows controlled as a single display.
"""
from openlp.core.common.registry import Registry


class DisplayGroup:
    """Forward display operations to each member window."""

    THEME_OVERRIDE_ITEM_NAMES = frozenset({'songs', 'bibles', 'timer', 'egwlibrary'})

    def __init__(self):
        self.members = []

    def add_display(self, display, theme_overrides=None):
        """Add a display window and its optional per-plugin theme overrides."""
        self.members.append((display, theme_overrides if theme_overrides is not None else {}))

    @property
    def primary_display(self):
        """Return the first member for code which requires a concrete window."""
        return self.members[0][0] if self.members else None

    def __len__(self):
        return len(self.members)

    def __bool__(self):
        return bool(self.members)

    def __iter__(self):
        return (display for display, _ in self.members)

    def __getattr__(self, name):
        # Guard against infinite recursion when ``members`` is not set yet (e.g. copy.copy, unpickling)
        if name == 'members':
            raise AttributeError(name)
        primary_display = self.primary_display
        if primary_display is None:
            raise AttributeError(name)
        attribute = getattr(primary_display, name)
        if not callable(attribute):
            return attribute

        def forward(*args, **kwargs):
            result = None
            for display, _ in self.members:
                current_result = getattr(display, name)(*args, **kwargs)
                if display is primary_display:
                    result = current_result
            return result

        return forward

    def set_theme(self, theme, *args, service_item_name=None, **kwargs):
        """Set a theme on every display, applying configured per-plugin overrides."""
        overrides_enabled = (service_item_name in self.THEME_OVERRIDE_ITEM_NAMES and
                             Registry().get('settings').value('themes/use per plugin display themes'))
        theme_manager = Registry().get('theme_manager') if overrides_enabled else None
        for display, theme_overrides in self.members:
            display_theme = theme
            theme_name = theme_overrides.get(service_item_name)
            if theme_manager and theme_name:
                # Fall back to the normal theme if the override theme no longer exists
                display_theme = theme_manager.get_theme_data(theme_name) or theme
            display.set_theme(display_theme, *args, **kwargs)
