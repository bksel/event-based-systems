import sys

from PySide6.QtWidgets import QPushButton, QVBoxLayout, QLabel, QWidget, QApplication
from PySide6.QtCore import QObject, Signal
from espresso.events import Event      
from espresso.state import Mode 
#TERMINAL: uv run python -m sim.gui.machine

ACTIONS = [
    ("Power on", Event.POWER_ON),
    ("Order espresso", Event.ORDER_ESPRESSO),
    ("Refill water", Event.REFILL_WATER),
]

class ActionPanel(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.buttons = []

        layout = QVBoxLayout(self)
        for label, event in ACTIONS:   #buttons for user actions
            buttonUser = QPushButton(label)
            buttonUser.clicked.connect(
                lambda checked=False, e=event: self.session.inject(e)
            )
            layout.addWidget(buttonUser)
            self.buttons.append((buttonUser, event))

            self.mode_label = QLabel() #machine mode -> 
            layout.addWidget(self.mode_label)
            self.session.state_changed.connect(self.refresh)
            self.refresh()

        self.session.state_changed.connect(self.refresh)

    def refresh(self):
        for buttonUser, event in self.buttons:
            buttonUser.setEnabled(True)


class FakeSession(QObject):
    state_changed = Signal()

    def __init__(self):
        super().__init__()
        self.mode = Mode.OFF 

    def inject(self, event):
        print("inject:", event)
        if event == Event.POWER_ON:
            self.mode = True  ##Power off button in simulator?
        #self.state_changed.emit() 

    def can_inject(self, event):
        if event == Event.POWER_ON:
            return not self.mode
        return self.mode

    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    my_session = FakeSession()
    window = ActionPanel(my_session)
    window.resize(300, 500)
    window.show()
    app.exec()

