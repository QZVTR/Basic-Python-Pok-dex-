import requests
from random import choice
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QLabel,
    QGridLayout,
    QFrame,
    QMessageBox,
    QScrollArea,
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput


class PokeCard(QFrame):
    def __init__(self, data):
        super().__init__()
        # --- Make it scrollable ---

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setStyleSheet(
            """
            QFrame {
                border: 2px solid #444;
                border-radius: 12px;
                padding: 10px;
                background: #fafafa;
                min-width: 140px;
                max-width: 600px;
            }
            QLabel {
                font-size: 12px;
                color: #000000;
            }
            QPushButton {
                background: #FF7F50;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                color: white;
            }
            QPushButton:hover {
                background: #FF4400;
            }
        """
        )

        cardLayout = QVBoxLayout()
        cardLayout.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter
        )

        # --- Name ---
        name = data.get("name", "?").title()
        nameLabel = QLabel(f"<b>{name}</b>")
        nameLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cardLayout.addWidget(nameLabel)

        # --- Image ---
        spriteUrl = data["sprites"].get("front_default")
        if spriteUrl:
            imgLabel = QLabel()
            imgData = requests.get(spriteUrl).content
            pixmap = QPixmap()
            pixmap.loadFromData(imgData)
            imgLabel.setPixmap(
                pixmap.scaled(96, 96, Qt.AspectRatioMode.KeepAspectRatio)
            )
            cardLayout.addWidget(imgLabel)

        # --- Types ---
        types = [t["type"]["name"].title() for t in data.get("types", [])]
        cardLayout.addWidget(QLabel("Type: " + ", ".join(types)))

        # --- Height & Weight ---
        h = data.get("height", 0) / 10
        w = data.get("weight", 0) / 10
        cardLayout.addWidget(QLabel(f"Height: {h}m"))
        cardLayout.addWidget(QLabel(f"Weight: {w}kg"))

        # --- Base Experience ---
        cardLayout.addWidget(
            QLabel(f"<b>Base EXP:</b> {data.get('base_experience', 0)}")
        )

        # --- Abilities ---
        abilities = []
        for a in data.get("abilities", []):
            abilityName = a["ability"]["name"].replace("-", " ").title()
            abilities.append(f"{abilityName}")

        if abilities:
            cardLayout.addWidget(QLabel("<b>Abilities</b>"))
            cardLayout.addWidget(QLabel("<br>".join(abilities)))

        # --- Hidden ability ---
        hidden = [
            a["ability"]["name"].replace("-", " ").title()
            for a in data.get("abilities", [])
            if a["is_hidden"]
        ]
        if hidden:
            cardLayout.addWidget(QLabel("<b>Hidden Abilities</b>"))
            cardLayout.addWidget(QLabel("<br>".join(hidden)))

        # --- Held Items ---
        heldItems = []
        for hi in data.get("held_items", []):
            itemName = hi["item"]["name"].replace("-", " ").title()
            heldItems.append(f"{itemName}")

        if heldItems:
            cardLayout.addWidget(QLabel("<b>Held Items</b>"))
            cardLayout.addWidget(QLabel("<br>".join(heldItems)))

        # --- Stats ---
        statLines = []
        for s in data.get("stats", []):
            stat_name = s["stat"]["name"].replace("-", " ").title()
            stat_val = s["base_stat"]
            statLines.append(f"{stat_name}: {stat_val}")

        cardLayout.addWidget(QLabel("<br>".join(statLines)))

        # --- Cry Sound Button ---
        cryBtn = QPushButton("🔊")
        cryBtn.setFixedSize(28, 28)
        cryBtn.clicked.connect(lambda: self.playCry(data["cries"].get("latest")))
        cardLayout.addWidget(cryBtn)

        self.setLayout(cardLayout)

        # Setup audio player
        self.player = QMediaPlayer()
        self.audio = QAudioOutput()
        self.player.setAudioOutput(self.audio)

    def playCry(self, url):
        if not url:
            QMessageBox.warning(self, "No sound", "This Pokémon has no cry audio!")
            return
        self.player.setSource(QUrl(url))
        self.player.play()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pokédex")
        self.resize(1000, 600)

        container = QWidget()
        outerLayout = QVBoxLayout()

        # --- Search Bar ---
        searchRow = QHBoxLayout()
        self.searchInput = QLineEdit()
        self.searchInput.setPlaceholderText("Search Pokémon...")
        searchBtn = QPushButton("Search")

        searchBtn.clicked.connect(self.searchPokemon)
        self.searchInput.returnPressed.connect(self.searchPokemon)

        searchRow.addWidget(self.searchInput)
        searchRow.addWidget(searchBtn)
        outerLayout.addLayout(searchRow)

        # --- Scrollable Grid Area ---
        self.scrollArea = QScrollArea()
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )  # optional
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Container inside scroll area
        self.gridContainer = QWidget()
        self.grid = QGridLayout()
        self.grid.setSpacing(14)
        self.gridContainer.setLayout(self.grid)

        self.scrollArea.setWidget(self.gridContainer)
        outerLayout.addWidget(self.scrollArea)

        container.setLayout(outerLayout)
        self.setCentralWidget(container)

    def searchPokemon(self):
        query = self.searchInput.text().strip().lower()
        if not query:
            return

        try:
            data = requests.get(f"https://pokeapi.co/api/v2/pokemon/{query}").json()

            self.clearGrid()
            card = PokeCard(data)
            self.grid.addWidget(card, 0, 0)

        except requests.exceptions.JSONDecodeError:
            self.clearGrid()
            self.grid.addWidget(QLabel("❌ Pokémon not found"), 0, 0)
        except Exception:
            self.clearGrid()
            self.grid.addWidget(QLabel("❌ Pokémon not found"), 0, 0)

    def clearGrid(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
