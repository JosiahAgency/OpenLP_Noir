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
Tests for the Bible import language selection dialog.
"""
from PySide6 import QtCore, QtTest, QtWidgets

from openlp.core.common.i18n import LANGUAGES
from openlp.plugins.bibles.forms.languageform import LanguageForm


def test_enter_accepts_selected_language(qapp, settings):
    """The language dialog can be completed using only the keyboard."""
    form = LanguageForm()

    def select_and_accept():
        form.language_combo_box.setCurrentIndex(1)
        form.language_combo_box.setFocus()
        QtTest.QTest.keyClick(form.language_combo_box, QtCore.Qt.Key.Key_Enter)

    QtCore.QTimer.singleShot(0, select_and_accept)
    QtCore.QTimer.singleShot(1000, lambda: form.reject() if form.isVisible() else None)

    result = form.exec('Test Bible')

    assert result == QtWidgets.QDialog.DialogCode.Accepted
    assert form.language_combo_box.itemData(form.language_combo_box.currentIndex()) == LANGUAGES[0].id
