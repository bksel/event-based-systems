import sys
import time

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# Python time module: time.monotonic() - CLOCK VALUE in seconds that only moves forward
#isn't affeceted by sytem-clock changes
#in-built methods: 
# timer.start()
# timer.stop()

class TimerDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QTimer stopwatch")
        self._elapsed = 0.0 #internal to this class
        self._started_at = None
        
        self.display = QLabel("0.0 s")

        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset")

        self.start_button.clicked.connect(self.start)
        self.pause_button.clicked.connect(self.pause)
        self.reset_button.clicked.connect(self.reset)

        buttons = QHBoxLayout()
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.pause_button)
        buttons.addWidget(self.reset_button)

        layout = QVBoxLayout(self)
        layout.addWidget(self.display)
        layout.addLayout(buttons)

        self.timer = QTimer(self)
        self.timer.setInterval(100) #100ms
        self.timer.timeout.connect(self.update_display) #   QTimer has its timeout signal
                                                        #when timeout is over, update_display will be called
        
    def start(self):
        if self.timer.isActive():
            return
        self._started_at = time.monotonic()
        self.timer.start() #isActive-> true 
        print(self._started_at)

    def pause(self):
        if self.timer.isActive() == False:
            return
        self._elapsed += time.monotonic() - self._started_at
        self._started_at = None
        self.timer.stop()
        self.update_display()

    def reset(self): #start from zero again
        self.timer.stop()
        self._elapsed = 0.0
        self._started_at = None
        self.update_display()


    def update_display(self): #every 100 ms
        elapsed = self._elapsed
        if self.timer.isActive():
            elapsed += time.monotonic() - self._started_at
        self.display.setText(f"{elapsed:.1f} s")

app = QApplication(sys.argv)
window = TimerDemo()
window.show()
sys.exit(app.exec())