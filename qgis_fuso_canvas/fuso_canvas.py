import math
import os
import re

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QIcon
from qgis.PyQt.QtWidgets import (
    QAction,
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from qgis.core import (
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsCsException,
    QgsProject,
    QgsSettings,
)


class FusoCanvasPlugin:
    PLUGIN_NAME = "Fuso UTM no Canvas"
    SETTINGS_PREFIX = "plugins/FusoUtmCanvas/"
    CORNERS = {
        "top_left": "Canto superior esquerdo",
        "top_right": "Canto superior direito",
        "bottom_left": "Canto inferior esquerdo",
        "bottom_right": "Canto inferior direito",
    }

    def __init__(self, iface):
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.project = QgsProject.instance()
        self.settings = QgsSettings()
        self.corner = self.settings.value(
            self.SETTINGS_PREFIX + "corner", "top_right"
        )
        if self.corner not in self.CORNERS:
            self.corner = "top_right"
        self.show_project_crs = self.settings.value(
            self.SETTINGS_PREFIX + "showProjectCrs", True, type=bool
        )
        self.semaphore_enabled = self.settings.value(
            self.SETTINGS_PREFIX + "semaphoreEnabled", True, type=bool
        )
        stored_font_size = self.settings.value(
            self.SETTINGS_PREFIX + "fontSize", 10, type=int
        )
        self.font_size = max(8, min(32, stored_font_size))
        self.text_color = self._setting_color("textColor", "#FFFFFF")
        self.background_color = self._setting_color("backgroundColor", "#19232D")
        self.same_zone_color = self._setting_color("sameZoneColor", "#237A57")
        self.different_zone_color = self._setting_color(
            "differentZoneColor", "#B84242"
        )
        self.transparency_enabled = self.settings.value(
            self.SETTINGS_PREFIX + "transparencyEnabled", True, type=bool
        )
        stored_transparency = self.settings.value(
            self.SETTINGS_PREFIX + "transparency", 20, type=int
        )
        self.transparency = max(0, min(100, stored_transparency))

        self.label = None
        self.current_area_zone = None
        self.show_action = None
        self.settings_action = None
        self.menu_actions = []

    def initGui(self):
        icon_path = os.path.join(os.path.dirname(__file__), "icon.png")
        self.show_action = QAction(
            QIcon(icon_path),
            "Mostrar fuso UTM no canvas",
            self.iface.mainWindow(),
        )
        self.show_action.setCheckable(True)
        self.show_action.setChecked(
            self.settings.value(self.SETTINGS_PREFIX + "visible", True, type=bool)
        )
        self.show_action.toggled.connect(self._set_visible)
        self.iface.addPluginToMenu(self.PLUGIN_NAME, self.show_action)
        self.iface.addToolBarIcon(self.show_action)
        self.menu_actions.append(self.show_action)

        self.settings_action = QAction(
            "Configuracoes...",
            self.iface.mainWindow(),
        )
        self.settings_action.triggered.connect(self._open_settings)
        self.iface.addPluginToMenu(self.PLUGIN_NAME, self.settings_action)
        self.menu_actions.append(self.settings_action)

        self.canvas.extentsChanged.connect(self._refresh_label)
        self.project.crsChanged.connect(self._refresh_label)
        if self.show_action.isChecked():
            self._set_visible(True)

    def unload(self):
        self.canvas.extentsChanged.disconnect(self._refresh_label)
        self.project.crsChanged.disconnect(self._refresh_label)
        for action in self.menu_actions:
            self.iface.removePluginMenu(self.PLUGIN_NAME, action)
        if self.show_action is not None:
            self.iface.removeToolBarIcon(self.show_action)
        self._remove_label()

    def _set_visible(self, visible):
        self.settings.setValue(self.SETTINGS_PREFIX + "visible", visible)
        if visible:
            self._create_label()
            self._refresh_label()
        else:
            self._remove_label()

    def _create_label(self):
        if self.label is not None:
            return
        self.label = QLabel(self.canvas.viewport())
        self.label.setObjectName("fusoUtmCanvasLabel")
        self.label.setTextFormat(Qt.PlainText)
        self.label.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self._apply_label_style()
        self.label.show()
        self.label.raise_()

    def _apply_label_style(self):
        if self.label is None:
            return
        self.label.setStyleSheet(
            "QLabel#fusoUtmCanvasLabel {"
            " background-color: %s;"
            " color: %s;"
            " font-size: %dpt;"
            " border: 1px solid rgba(255, 255, 255, 150);"
            " border-radius: 4px;"
            " padding: 5px 8px;"
            " font-weight: bold;"
            "}"
            % (self._background_rgba(), self.text_color, self.font_size)
        )

    def _active_background_color(self):
        if self.semaphore_enabled and self.current_area_zone is not None:
            project_zone = self._utm_zone_from_crs(self.project.crs())
            if project_zone is not None:
                if project_zone == self.current_area_zone:
                    return self.same_zone_color
                return self.different_zone_color
        return self.background_color

    def _background_rgba(self):
        color = QColor(self._active_background_color())
        transparency = self.transparency if self.transparency_enabled else 0
        alpha = int(round(255 * (100 - transparency) / 100.0))
        return "rgba({}, {}, {}, {})".format(
            color.red(), color.green(), color.blue(), alpha
        )

    def _setting_color(self, key, default):
        value = self.settings.value(self.SETTINGS_PREFIX + key, default, type=str)
        color = QColor(value)
        return color.name() if color.isValid() else default

    def _create_color_picker(self, parent, initial_color, title):
        control = QWidget(parent)
        layout = QHBoxLayout(control)
        layout.setContentsMargins(0, 0, 0, 0)

        swatch = QLabel(control)
        swatch.setFixedSize(36, 22)
        value_label = QLabel(initial_color, control)
        choose_button = QPushButton("Escolher...", control)

        def update_swatch(color):
            swatch.setStyleSheet(
                "background-color: {}; border: 1px solid palette(mid);".format(color)
            )

        def choose_color():
            selected = QColorDialog.getColor(
                QColor(value_label.text()), parent, title
            )
            if selected.isValid():
                color = selected.name()
                value_label.setText(color)
                update_swatch(color)

        update_swatch(initial_color)
        choose_button.clicked.connect(choose_color)
        layout.addWidget(swatch)
        layout.addWidget(value_label)
        layout.addWidget(choose_button)
        layout.addStretch()
        return control, value_label

    def _open_settings(self):
        dialog = QDialog(self.iface.mainWindow())
        dialog.setWindowTitle("Configuracoes - Fuso UTM no Canvas")
        dialog.setMinimumWidth(440)
        layout = QVBoxLayout(dialog)
        tabs = QTabWidget(dialog)

        general_tab = QWidget(tabs)
        general_form = QFormLayout(general_tab)
        visible_checkbox = QCheckBox("Mostrar fuso no canvas", general_tab)
        visible_checkbox.setChecked(self.show_action.isChecked())
        crs_checkbox = QCheckBox("Mostrar CRS do projeto na etiqueta", general_tab)
        crs_checkbox.setChecked(self.show_project_crs)
        semaphore_checkbox = QCheckBox(
            "Ativar semaforo de fusos (verde/vermelho)", general_tab
        )
        semaphore_checkbox.setChecked(self.semaphore_enabled)
        corner_combo = QComboBox(general_tab)
        for key, title in self.CORNERS.items():
            corner_combo.addItem(title, key)
        corner_index = corner_combo.findData(self.corner)
        if corner_index >= 0:
            corner_combo.setCurrentIndex(corner_index)
        general_form.addRow("Posicao no canvas:", corner_combo)
        general_form.addRow(visible_checkbox)
        general_form.addRow(crs_checkbox)
        general_form.addRow(semaphore_checkbox)
        general_form.addRow(
            QLabel(
                "Com CRS do projeto nao UTM, usa a cor neutra configurada.",
                general_tab,
            )
        )
        tabs.addTab(general_tab, "Geral")

        appearance_tab = QWidget(tabs)
        appearance_form = QFormLayout(appearance_tab)
        font_size_spin = QSpinBox(appearance_tab)
        font_size_spin.setRange(8, 32)
        font_size_spin.setSuffix(" pt")
        font_size_spin.setValue(self.font_size)
        transparency_checkbox = QCheckBox(
            "Aplicar transparencia ao fundo", appearance_tab
        )
        transparency_checkbox.setChecked(self.transparency_enabled)
        transparency_spin = QSpinBox(appearance_tab)
        transparency_spin.setRange(0, 100)
        transparency_spin.setSuffix(" %")
        transparency_spin.setValue(self.transparency)
        transparency_spin.setEnabled(self.transparency_enabled)
        transparency_checkbox.toggled.connect(transparency_spin.setEnabled)
        text_color_control, text_color_label = self._create_color_picker(
            appearance_tab, self.text_color, "Cor do texto"
        )
        background_color_control, background_color_label = self._create_color_picker(
            appearance_tab, self.background_color, "Cor de fundo"
        )
        same_zone_control, same_zone_label = self._create_color_picker(
            appearance_tab, self.same_zone_color, "Cor para mesmo fuso"
        )
        different_zone_control, different_zone_label = self._create_color_picker(
            appearance_tab, self.different_zone_color, "Cor para fuso diferente"
        )
        appearance_form.addRow("Tamanho da fonte:", font_size_spin)
        appearance_form.addRow(transparency_checkbox)
        appearance_form.addRow("Transparencia:", transparency_spin)
        appearance_form.addRow("Cor do texto:", text_color_control)
        appearance_form.addRow("Fundo neutro:", background_color_control)
        appearance_form.addRow("Mesmo fuso:", same_zone_control)
        appearance_form.addRow("Fuso diferente:", different_zone_control)
        tabs.addTab(appearance_tab, "Aparencia")

        layout.addWidget(tabs)
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            parent=dialog,
        )
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        if dialog.exec_() != QDialog.Accepted:
            return

        self.corner = corner_combo.currentData()
        self.show_project_crs = crs_checkbox.isChecked()
        self.semaphore_enabled = semaphore_checkbox.isChecked()
        self.font_size = font_size_spin.value()
        self.text_color = text_color_label.text()
        self.background_color = background_color_label.text()
        self.same_zone_color = same_zone_label.text()
        self.different_zone_color = different_zone_label.text()
        self.transparency_enabled = transparency_checkbox.isChecked()
        self.transparency = transparency_spin.value()
        self.settings.setValue(self.SETTINGS_PREFIX + "corner", self.corner)
        self.settings.setValue(
            self.SETTINGS_PREFIX + "showProjectCrs", self.show_project_crs
        )
        self.settings.setValue(
            self.SETTINGS_PREFIX + "semaphoreEnabled", self.semaphore_enabled
        )
        self.settings.setValue(self.SETTINGS_PREFIX + "fontSize", self.font_size)
        self.settings.setValue(self.SETTINGS_PREFIX + "textColor", self.text_color)
        self.settings.setValue(
            self.SETTINGS_PREFIX + "backgroundColor", self.background_color
        )
        self.settings.setValue(
            self.SETTINGS_PREFIX + "sameZoneColor", self.same_zone_color
        )
        self.settings.setValue(
            self.SETTINGS_PREFIX + "differentZoneColor", self.different_zone_color
        )
        self.settings.setValue(
            self.SETTINGS_PREFIX + "transparencyEnabled",
            self.transparency_enabled,
        )
        self.settings.setValue(
            self.SETTINGS_PREFIX + "transparency", self.transparency
        )
        self._apply_label_style()
        self.show_action.setChecked(visible_checkbox.isChecked())
        self._refresh_label()

    def _remove_label(self):
        if self.label is not None:
            self.label.deleteLater()
            self.label = None

    def _refresh_label(self, *args):
        if self.label is None:
            return
        self.current_area_zone = self._area_zone()
        text = self._zone_text()
        self.label.setText(text)
        self._apply_label_style()
        self.label.adjustSize()
        self._position_label()
        self.label.raise_()

    def _position_label(self):
        if self.label is None:
            return
        margin = 12
        width = self.canvas.viewport().width()
        height = self.canvas.viewport().height()
        label_width = self.label.width()
        label_height = self.label.height()

        if self.corner.endswith("left"):
            x = margin
        else:
            x = width - label_width - margin
        if self.corner.startswith("top"):
            y = margin
        else:
            y = height - label_height - margin
        self.label.move(max(margin, x), max(margin, y))

    def _zone_text(self):
        area_zone = self.current_area_zone
        if area_zone is None:
            area_text = "Area de trabalho: fuso indisponivel"
        else:
            area_text = "Area de trabalho: UTM {:02d}{}".format(*area_zone)
        if self.show_project_crs:
            return "{}\n{}".format(area_text, self._project_crs_text())
        return area_text

    def _area_zone(self):
        crs = self.project.crs()
        if not crs.isValid():
            return None

        center = self.canvas.extent().center()
        try:
            to_geographic = QgsCoordinateTransform(
                crs, QgsCoordinateReferenceSystem("EPSG:4326"), self.project
            )
            geographic_center = to_geographic.transform(center)
        except QgsCsException:
            return None

        longitude = geographic_center.x()
        latitude = geographic_center.y()
        if (
            not math.isfinite(longitude)
            or not math.isfinite(latitude)
            or not -180.0 <= longitude <= 180.0
            or not -90.0 <= latitude <= 90.0
        ):
            return None
        zone = max(1, min(60, int(math.floor((longitude + 180.0) / 6.0)) + 1))
        hemisphere = "N" if latitude >= 0 else "S"
        return zone, hemisphere

    @staticmethod
    def _utm_zone_from_crs(crs):
        if not crs.isValid():
            return None

        proj_definition = crs.toProj() if hasattr(crs, "toProj") else ""
        zone_match = re.search(r"(?:^|\s)\+zone=(\d+)", proj_definition)
        if zone_match:
            zone = int(zone_match.group(1))
            if 1 <= zone <= 60:
                hemisphere = (
                    "S"
                    if re.search(r"(?:^|\s)\+south(?:\s|$)", proj_definition)
                    else "N"
                )
                return zone, hemisphere

        description_match = re.search(
            r"\bUTM\s+zone\s+(\d{1,2})\s*([NS])\b",
            crs.description(),
            re.IGNORECASE,
        )
        if description_match:
            zone = int(description_match.group(1))
            if 1 <= zone <= 60:
                return zone, description_match.group(2).upper()

        authid_match = re.fullmatch(r"EPSG:(\d+)", crs.authid())
        if not authid_match:
            return None
        code = int(authid_match.group(1))
        for first_code, hemisphere in ((32601, "N"), (32701, "S")):
            zone = code - first_code + 1
            if 1 <= zone <= 60:
                return zone, hemisphere
        return None

    def _project_crs_text(self):
        crs = self.project.crs()
        if not crs.isValid():
            return "CRS do projeto: indisponivel"

        description = crs.description().strip()
        authid = crs.authid().strip()
        if description and authid and description != authid:
            return "CRS do projeto: {} ({})".format(description, authid)
        return "CRS do projeto: {}".format(authid or description)
