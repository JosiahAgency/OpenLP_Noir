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
Tests for the DisplayGroup class.
"""
from unittest.mock import MagicMock, patch

from openlp.core.display.group import DisplayGroup


def test_display_group_forwards_calls_to_each_member():
    """Test that display methods are forwarded to each member."""
    first_display = MagicMock()
    second_display = MagicMock()
    group = DisplayGroup()
    group.add_display(first_display)
    group.add_display(second_display)

    group.load_verses(['slide'])

    first_display.load_verses.assert_called_once_with(['slide'])
    second_display.load_verses.assert_called_once_with(['slide'])


def test_display_group_set_theme_uses_enabled_plugin_overrides():
    """Test that each member receives its selected plugin-specific theme."""
    first_display = MagicMock()
    second_display = MagicMock()
    settings = MagicMock()
    settings.value.return_value = True
    theme_manager = MagicMock()
    theme_manager.get_theme_data.side_effect = ['first theme', 'second theme']
    group = DisplayGroup()
    group.add_display(first_display, {'songs': 'Theme 1'})
    group.add_display(second_display, {'songs': 'Theme 2'})
    with patch('openlp.core.common.registry.Registry') as mock_registry:
        mock_registry.return_value.get.side_effect = lambda name: {
            'settings': settings,
            'theme_manager': theme_manager
        }[name]

        group.set_theme('service theme', service_item_name='songs', is_sync=True)

    first_display.set_theme.assert_called_once_with('first theme', is_sync=True)
    second_display.set_theme.assert_called_once_with('second theme', is_sync=True)


def test_display_group_ignores_plugin_overrides_when_mode_is_disabled():
    """Test that normal OpenLP theme resolution remains the default."""
    display = MagicMock()
    settings = MagicMock()
    settings.value.return_value = False
    group = DisplayGroup()
    group.add_display(display, {'songs': 'Screen Theme'})
    with patch('openlp.core.common.registry.Registry') as mock_registry:
        mock_registry.return_value.get.return_value = settings

        group.set_theme('service theme', service_item_name='songs')

    display.set_theme.assert_called_once_with('service theme')


def test_display_group_ignores_overrides_for_unsupported_items():
    """Test that per-display themes do not override themes for other item plugins."""
    display = MagicMock()
    group = DisplayGroup()
    group.add_display(display, {'songs': 'Theme 1'})

    group.set_theme('service theme', service_item_name='images')

    display.set_theme.assert_called_once_with('service theme')
