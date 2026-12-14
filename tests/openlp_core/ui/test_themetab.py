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
Package to test the openlp.core.ui.ThemeTab package.
"""
from unittest.mock import MagicMock, patch

from PySide6 import QtCore

from openlp.core.common.registry import Registry
from openlp.core.display.screens import Screen
from openlp.core.ui.settingsform import SettingsForm
from openlp.core.ui.themestab import ThemesTab


def test_save_triggers_processes_true(mock_settings):
    """
    Test that the global theme event is triggered when the tab is visited.
    """
    # GIVEN: A new Advanced Tab
    mock_settings.value.return_value = False
    settings_form = SettingsForm(None)
    themes_tab = ThemesTab(settings_form)
    Registry().register('renderer', MagicMock())
    themes_tab.tab_visited = True
    # WHEN: I change search as type check box
    themes_tab.save()

    # THEN: we should have two post save processed to run
    assert 1 == len(settings_form.processes), 'One post save processes should be created'


def test_save_triggers_processes_false(mock_settings):
    """
    Test that the global theme event is not triggered when the tab is not visited.
    """
    # GIVEN: A new Advanced Tab
    mock_settings.value.return_value = False
    settings_form = SettingsForm(None)
    themes_tab = ThemesTab(settings_form)
    Registry().register('renderer', MagicMock())
    themes_tab.tab_visited = False
    # WHEN: I change search as type check box
    themes_tab.save()

    # THEN: we should have two post save processed to run
    assert 0 == len(settings_form.processes), 'No post save processes should be created'


def test_save_plugin_display_theme_overrides(mock_settings):
    """Test that plugin and screen theme selections are saved and trigger a live refresh."""
    mock_settings.value.return_value = False
    settings_form = SettingsForm(None)
    renderer = MagicMock()
    theme_manager = MagicMock()
    theme_manager.get_theme_names.return_value = ['Theme A']
    Registry().register('renderer', renderer)
    Registry().register('theme_manager', theme_manager)

    screen = Screen(0, QtCore.QRect(0, 0, 1920, 1080), is_display=True)
    screens = MagicMock()
    screens.__iter__.return_value = [screen]
    screens.__getitem__.side_effect = lambda number: screen
    with patch('openlp.core.ui.themestab.ScreenList', return_value=screens):
        themes_tab = ThemesTab(settings_form)
        themes_tab.display_theme_check_box.setChecked(True)
        themes_tab.display_theme_combos[(0, 'songs')].setCurrentIndex(1)

        themes_tab.save()

    assert screen.theme_overrides == {'songs': 'Theme A'}
    screens.save_screen_settings.assert_called_once()
    assert 'theme_display_overrides_changed' in settings_form.processes
