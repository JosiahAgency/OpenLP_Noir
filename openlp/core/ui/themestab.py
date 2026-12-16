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
The Themes configuration tab
"""
from functools import partial

from PySide6 import QtCore, QtGui, QtWidgets

from openlp.core.common import ThemeLevel
from openlp.core.common.i18n import UiStrings, translate
from openlp.core.common.registry import Registry
from openlp.core.display.screens import ScreenList
from openlp.core.lib.settingstab import SettingsTab
from openlp.core.lib.ui import find_and_set_in_combo_box
from openlp.core.ui.icons import UiIcons


class ThemesTab(SettingsTab):
    """
    ThemesTab is the theme settings tab in the settings dialog.
    """
    DISPLAY_THEME_PLUGINS = (
        ('songs', 'Songs'),
        ('bibles', 'Bible'),
        ('timer', 'Timer'),
        ('egwlibrary', 'EGW Library')
    )

    def __init__(self, parent):
        """
        Constructor
        """
        self.icon_path = UiIcons().theme
        theme_translated = translate('OpenLP.ThemesTab', 'Themes')
        super(ThemesTab, self).__init__(parent, 'Themes', theme_translated)

    def setup_ui(self):
        """
        Set up the UI

        Left column: everything about which theme gets picked (global theme, theme level, universal settings).
        Right column: the per-plugin, per-display overrides, which need the most room.
        """
        self.setObjectName('ThemesTab')
        super(ThemesTab, self).setup_ui()
        # Global theme
        self.global_group_box = QtWidgets.QGroupBox(self.left_column)
        self.global_group_box.setObjectName('global_group_box')
        self.global_group_box_layout = QtWidgets.QVBoxLayout(self.global_group_box)
        self.global_group_box_layout.setObjectName('global_group_box_layout')
        self.default_combo_box = QtWidgets.QComboBox(self.global_group_box)
        self.default_combo_box.setSizeAdjustPolicy(
            QtWidgets.QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.default_combo_box.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        self.default_combo_box.setObjectName('default_combo_box')
        self.global_group_box_layout.addWidget(self.default_combo_box)
        self.default_list_view = QtWidgets.QLabel(self.global_group_box)
        self.default_list_view.setObjectName('default_list_view')
        self.global_group_box_layout.addWidget(self.default_list_view)
        self.left_layout.addWidget(self.global_group_box)
        # Theme level (sits directly under the global theme it falls back to)
        self.level_group_box = QtWidgets.QGroupBox(self.left_column)
        self.level_group_box.setObjectName('level_group_box')
        self.level_layout = QtWidgets.QFormLayout(self.level_group_box)
        self.level_layout.setLabelAlignment(QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignTop)
        self.level_layout.setFormAlignment(QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignTop)
        self.level_layout.setObjectName('level_layout')
        self.song_level_radio_button = QtWidgets.QRadioButton(self.level_group_box)
        self.song_level_radio_button.setObjectName('song_level_radio_button')
        self.song_level_label = QtWidgets.QLabel(self.level_group_box)
        self.song_level_label.setObjectName('song_level_label')
        self.level_layout.addRow(self.song_level_radio_button, self.song_level_label)
        self.service_level_radio_button = QtWidgets.QRadioButton(self.level_group_box)
        self.service_level_radio_button.setObjectName('service_level_radio_button')
        self.service_level_label = QtWidgets.QLabel(self.level_group_box)
        self.service_level_label.setObjectName('service_level_label')
        self.level_layout.addRow(self.service_level_radio_button, self.service_level_label)
        self.global_level_radio_button = QtWidgets.QRadioButton(self.level_group_box)
        self.global_level_radio_button.setObjectName('global_level_radio_button')
        self.global_level_label = QtWidgets.QLabel(self.level_group_box)
        self.global_level_label.setObjectName('global_level_label')
        self.level_layout.addRow(self.global_level_radio_button, self.global_level_label)
        label_top_margin = (self.song_level_radio_button.sizeHint().height() -
                            self.song_level_label.sizeHint().height()) // 2
        for label in [self.song_level_label, self.service_level_label, self.global_level_label]:
            rect = label.rect()
            rect.setTop(rect.top() + label_top_margin)
            label.setFrameRect(rect)
            label.setWordWrap(True)
        self.left_layout.addWidget(self.level_group_box)
        # Universal settings
        self.universal_group_box = QtWidgets.QGroupBox(self.left_column)
        self.universal_group_box.setObjectName('universal_group_box')
        self.universal_group_box_layout = QtWidgets.QVBoxLayout(self.universal_group_box)
        self.universal_group_box_layout.setObjectName('universal_group_box_layout')
        self.item_transitions_check_box = QtWidgets.QCheckBox(self.universal_group_box)
        self.item_transitions_check_box.setObjectName('item_transitions_check_box')
        self.universal_group_box_layout.addWidget(self.item_transitions_check_box)
        self.theme_hot_reload = QtWidgets.QCheckBox(self.universal_group_box)
        self.theme_hot_reload.setObjectName('theme_hot_reload')
        self.universal_group_box_layout.addWidget(self.theme_hot_reload)
        self.left_layout.addWidget(self.universal_group_box)
        self.left_layout.addStretch()
        # Per-plugin display themes (right column, one tab per display)
        self.display_theme_group_box = QtWidgets.QGroupBox(self.right_column)
        self.display_theme_group_box.setObjectName('display_theme_group_box')
        self.display_theme_group_layout = QtWidgets.QVBoxLayout(self.display_theme_group_box)
        self.display_theme_check_box = QtWidgets.QCheckBox(self.display_theme_group_box)
        self.display_theme_check_box.setObjectName('display_theme_check_box')
        self.display_theme_group_layout.addWidget(self.display_theme_check_box)
        self.display_theme_info = QtWidgets.QLabel(self.display_theme_group_box)
        self.display_theme_info.setWordWrap(True)
        self.display_theme_group_layout.addWidget(self.display_theme_info)
        self.display_theme_tabs = QtWidgets.QTabWidget(self.display_theme_group_box)
        self.display_theme_tabs.setObjectName('display_theme_tabs')
        self.display_theme_group_layout.addWidget(self.display_theme_tabs)
        self.right_layout.addWidget(self.display_theme_group_box)
        self.right_layout.addStretch()
        self.song_level_radio_button.clicked.connect(self.on_song_level_button_clicked)
        self.service_level_radio_button.clicked.connect(self.on_service_level_button_clicked)
        self.global_level_radio_button.clicked.connect(self.on_global_level_button_clicked)
        self.default_combo_box.activated.connect(self.on_default_combo_box_changed)
        self.display_theme_check_box.toggled.connect(self.display_theme_tabs.setEnabled)
        Registry().register_function('theme_update_list', self.update_theme_list)

    def retranslate_ui(self):
        """
        Translate the UI on the fly
        """
        self.tab_title_visible = UiStrings().Themes
        self.global_group_box.setTitle(translate('OpenLP.ThemesTab', 'Global Theme'))
        self.universal_group_box.setTitle(translate('OpenLP.ThemesTab', 'Universal Settings'))
        self.item_transitions_check_box.setText(translate('OpenLP.ThemesTab', '&Transition between service items'))
        self.theme_hot_reload.setText(translate('OpenLP.ThemesTab', '&Reload live theme when changed'))
        self.level_group_box.setTitle(translate('OpenLP.ThemesTab', 'Theme Level'))
        self.display_theme_group_box.setTitle(translate('OpenLP.ThemesTab', 'Per-Plugin Display Themes'))
        self.display_theme_check_box.setText(
            translate('OpenLP.ThemesTab', 'Use per-plugin themes on each display'))
        self.display_theme_info.setText(
            translate('OpenLP.ThemesTab', 'Choose a theme per plugin for each display. These override the service '
                                          'and global theme. Displays marked with \u2022 have overrides.'))
        self.song_level_radio_button.setText(translate('OpenLP.ThemesTab', 'S&ong Level'))
        self.song_level_label.setText(
            translate('OpenLP.ThemesTab', 'Use the theme from each song in the database. If a song doesn\'t have a '
                                          'theme associated with it, then use the service\'s theme. If the service '
                                          'doesn\'t have a theme, then use the global theme.'))
        self.service_level_radio_button.setText(translate('OpenLP.ThemesTab', '&Service Level'))
        self.service_level_label.setText(
            translate('OpenLP.ThemesTab', 'Use the theme from the service, overriding any of the individual '
                                          'songs\' themes. If the service doesn\'t have a theme, then use the global '
                                          'theme.'))
        self.global_level_radio_button.setText(translate('OpenLP.ThemesTab', '&Global Level'))
        self.global_level_label.setText(translate('OpenLP.ThemesTab', 'Use the global theme, overriding any themes '
                                                                      'associated with either the service or the '
                                                                      'songs.'))

    def load(self):
        """
        Load the theme settings into the tab
        """
        self.theme_level = self.settings.value('themes/theme level')
        self.global_theme = self.settings.value('themes/global theme')
        self.item_transitions_check_box.setChecked(self.settings.value('themes/item transitions'))
        self.theme_hot_reload.setChecked(self.settings.value('themes/hot reload'))
        self.display_theme_check_box.setChecked(self.settings.value('themes/use per plugin display themes'))
        self.display_theme_tabs.setEnabled(self.display_theme_check_box.isChecked())
        if Registry().has('theme_manager'):
            theme_names = Registry().get('theme_manager').get_theme_names()
        else:
            theme_names = []
        self._build_display_theme_grid(theme_names)
        if self.theme_level == ThemeLevel.Global:
            self.global_level_radio_button.setChecked(True)
        elif self.theme_level == ThemeLevel.Service:
            self.service_level_radio_button.setChecked(True)
        else:
            self.song_level_radio_button.setChecked(True)

    def save(self):
        """
        Save the settings
        """
        theme_level = self.settings.value('themes/theme level')
        global_theme = self.settings.value('themes/global theme')
        self.settings.setValue('themes/theme level', self.theme_level)
        self.settings.setValue('themes/global theme', self.global_theme)
        self.settings.setValue('themes/item transitions', self.item_transitions_check_box.isChecked())
        self.settings.setValue('themes/hot reload', self.theme_hot_reload.isChecked())
        display_themes_enabled = self.display_theme_check_box.isChecked()
        display_themes_were_enabled = self.settings.value('themes/use per plugin display themes')
        self.settings.setValue('themes/use per plugin display themes', display_themes_enabled)
        screens = ScreenList()
        old_display_themes = {screen.number: dict(screen.theme_overrides) for screen in screens}
        for (screen_number, plugin_name), combo_box in self.display_theme_combos.items():
            screen = self._display_theme_screens[screen_number]
            theme_name = combo_box.currentData()
            if theme_name:
                screen.theme_overrides[plugin_name] = theme_name
            else:
                screen.theme_overrides.pop(plugin_name, None)
        display_themes_changed = old_display_themes != {
            screen.number: dict(screen.theme_overrides) for screen in screens
        }
        if display_themes_changed:
            screens.save_screen_settings()
        if display_themes_were_enabled != display_themes_enabled or display_themes_changed:
            self.settings_form.register_post_process('theme_display_overrides_changed')
        self.renderer.set_theme_level(self.theme_level)
        if theme_level != self.theme_level:
            self.settings_form.register_post_process('theme_level_changed')
        if global_theme != self.global_theme:
            self.settings_form.register_post_process('reload_global_theme')
        if self.tab_visited:
            self.settings_form.register_post_process('theme_update_list')
        self.tab_visited = False

    def tab_visible(self):
        """Refresh the display tabs when the configured monitors change."""
        current_values = {key: combo_box.currentData() for key, combo_box in self.display_theme_combos.items()}
        self._build_display_theme_grid(self._theme_names, current_values)

    def _build_display_theme_grid(self, theme_names, current_values=None):
        """Build one tab per display, each with a plugin-by-theme form."""
        self._theme_names = list(theme_names)
        self._theme_icons = {}
        current_values = current_values or {}
        previous_index = self.display_theme_tabs.currentIndex()
        self.display_theme_combos = {}
        self._display_theme_tab_index = {}
        while self.display_theme_tabs.count():
            page = self.display_theme_tabs.widget(0)
            self.display_theme_tabs.removeTab(0)
            page.deleteLater()
        screens = [screen for screen in ScreenList() if screen.is_display]
        self._display_theme_screens = {screen.number: screen for screen in screens}
        for index, screen in enumerate(screens):
            page = self._build_display_theme_page(screen, current_values)
            self.display_theme_tabs.addTab(page, str(screen))
            self._display_theme_tab_index[screen.number] = index
            self._update_display_tab_title(screen.number)
        if 0 <= previous_index < self.display_theme_tabs.count():
            self.display_theme_tabs.setCurrentIndex(previous_index)

    def _build_display_theme_page(self, screen, current_values):
        """Build the plugin/theme form for a single display."""
        page = QtWidgets.QWidget()
        page_layout = QtWidgets.QVBoxLayout(page)
        form = QtWidgets.QFormLayout()
        form.setFieldGrowthPolicy(QtWidgets.QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        for plugin_name, plugin_label in self.DISPLAY_THEME_PLUGINS:
            combo_box = QtWidgets.QComboBox(page)
            combo_box.setObjectName(f'{plugin_name}_{screen.number}_theme_combo_box')
            combo_box.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
            combo_box.setIconSize(QtCore.QSize(48, 27))
            combo_box.addItem(translate('OpenLP.ThemesTab', 'Follow OpenLP themes'), None)
            for theme_name in self._theme_names:
                combo_box.addItem(self._theme_icon(theme_name), theme_name, theme_name)
            selected_theme = current_values.get(
                (screen.number, plugin_name), screen.theme_overrides.get(plugin_name))
            combo_box.setCurrentIndex(max(combo_box.findData(selected_theme), 0))
            combo_box.currentIndexChanged.connect(partial(self._on_display_theme_changed, screen.number))
            form.addRow(translate('OpenLP.ThemesTab', plugin_label), combo_box)
            self.display_theme_combos[(screen.number, plugin_name)] = combo_box
        page_layout.addLayout(form)
        reset_button = QtWidgets.QPushButton(translate('OpenLP.ThemesTab', 'Reset this display'), page)
        reset_button.setObjectName(f'reset_{screen.number}_themes_button')
        reset_button.clicked.connect(partial(self._reset_display_themes, screen.number))
        page_layout.addWidget(reset_button, 0, QtCore.Qt.AlignmentFlag.AlignRight)
        page_layout.addStretch()
        return page

    def _theme_icon(self, theme_name):
        """Return a small thumbnail for a theme, or an empty icon if there is none."""
        if theme_name not in self._theme_icons:
            icon = QtGui.QIcon()
            if Registry().has('theme_manager'):
                pixmap = QtGui.QPixmap(str(self.theme_manager.theme_path / f'{theme_name}.png'))
                if not pixmap.isNull():
                    icon = QtGui.QIcon(pixmap.scaled(48, 27, QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                                                     QtCore.Qt.TransformationMode.SmoothTransformation))
            self._theme_icons[theme_name] = icon
        return self._theme_icons[theme_name]

    def _on_display_theme_changed(self, screen_number, _index=None):
        """Keep the tab title marker in sync with the selections."""
        self._update_display_tab_title(screen_number)

    def _update_display_tab_title(self, screen_number):
        """Mark a display's tab when any plugin on it has a theme override."""
        has_overrides = any(combo_box.currentData() for (number, _), combo_box in self.display_theme_combos.items()
                            if number == screen_number)
        title = str(self._display_theme_screens[screen_number])
        self.display_theme_tabs.setTabText(self._display_theme_tab_index[screen_number],
                                           f'{title} \u2022' if has_overrides else title)

    def _reset_display_themes(self, screen_number):
        """Set every plugin on one display back to following OpenLP themes."""
        for (number, _), combo_box in self.display_theme_combos.items():
            if number == screen_number:
                combo_box.setCurrentIndex(0)

    def on_song_level_button_clicked(self):
        """
        Set the theme level
        """
        self.theme_level = ThemeLevel.Song

    def on_service_level_button_clicked(self):
        """
        Set the theme level
        """
        self.theme_level = ThemeLevel.Service

    def on_global_level_button_clicked(self):
        """
        Set the theme level
        """
        self.theme_level = ThemeLevel.Global

    def on_default_combo_box_changed(self, value):
        """
        Set the global default theme
        """
        self.global_theme = self.default_combo_box.currentText()
        # self.renderer.set_global_theme()
        self._preview_global_theme()

    def update_theme_list(self, theme_list):
        """
        Called from ThemeManager when the Themes have changed.

        :param theme_list: The list of available themes::

                ['Bible Theme', 'Song Theme']
        """
        # Reload as may have been triggered by the ThemeManager.
        self.global_theme = self.settings.value('themes/global theme')
        current_values = {key: combo_box.currentData() for key, combo_box in self.display_theme_combos.items()}
        self._build_display_theme_grid(theme_list, current_values)
        self.default_combo_box.clear()
        self.default_combo_box.addItems(theme_list)
        find_and_set_in_combo_box(self.default_combo_box, self.global_theme)
        # self.renderer.set_global_theme()
        self.renderer.set_theme_level(self.theme_level)
        if self.global_theme != '':
            self._preview_global_theme()

    def _preview_global_theme(self):
        """
        Utility method to update the global theme preview image.
        """
        image_path = self.theme_manager.theme_path / '{file_name}.png'.format(file_name=self.global_theme)
        preview = QtGui.QPixmap(str(image_path))
        if not preview.isNull():
            preview = preview.scaled(300, 255, QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                                     QtCore.Qt.TransformationMode.SmoothTransformation)
        self.default_list_view.setPixmap(preview)
