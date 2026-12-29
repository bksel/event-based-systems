import sys

from PySide6.QtWidgets import QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QWidget, QApplication
from PySide6.QtWidgets import QListWidget, QGroupBox
from PySide6.QtCore import QObject, Signal, Qt

from espresso import FixedOrderPolicy, Simulator
                                        #imports methods inject, step ...
from espresso.events import Event, COMPLETION, E_OBS      
from espresso.state import State 
from espresso.model import feasible

#TERMINAL: uv run python -m sim.gui.machine


ORDERS = [
    ("Power on", Event.POWER_ON),
    ("Espresso", Event.ORDER_ESPRESSO),
    ("Americano", Event.ORDER_AMERICANO),
    ("Cappuccino", Event.ORDER_CAPPUCCINO),
    ("Place cup", Event.CUP_PLACED)   #TODO: delete when simulator starts with a placed cup
]

SERVICES = [
    ("Refill water", Event.REFILL_WATER),
    ("Refill beans", Event.REFILL_BEANS),
    ("Refill milk", Event.REFILL_MILK),
    ("Empty bin", Event.EMPTY_BIN),
]

FAULTS = [
    ("Water empty", Event.WATER_EMPTY),
    ("Beans empty", Event.BEANS_EMPTY),
    ("Milk empty", Event.MILK_EMPTY),
    ("Bin full", Event.BIN_FULL),
]


class ActionPanel(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.buttons = []
        self.last_event = None

        layout = QVBoxLayout(self)

        for title, event_group in (
            ("Orders", ORDERS),
            ("Services", SERVICES),
            ("Faults", FAULTS),
        ):
            group = QGroupBox(title)
            group_layout = QHBoxLayout(group)
            for label, event in event_group:  
                buttonUser = QPushButton(label) #buttons for user actions
                buttonUser.clicked.connect(
                    lambda checked=False, e = event: self.session.inject(e)
                )
                group_layout.addWidget(buttonUser)
                self.buttons.append((buttonUser, event))  
            layout.addWidget(group) #box - event group


        next_step = QPushButton("→")
        next_step.setFixedSize(32, 32)
        next_step.clicked.connect(lambda checked=False: self.session.step())
        layout.addWidget(next_step, alignment = Qt.AlignmentFlag.AlignHCenter)
        self.session.state_changed.connect(self.refresh)
        self.refresh()
        

    """def on_click(self, button, event):
        self.last_event = event
        print("clicked:", button.text())    #user friendly name of the event
        self.session.inject(event)"""

    def refresh(self):
        for buttonUser, event in self.buttons:
            buttonUser.setEnabled(True)



class EventLogPanel(QWidget):
    def __init__(self, session):
        super().__init__()
        self.entries = QListWidget() #puts each h QListWidgetItem in the list
        layout = QVBoxLayout(self)
        self.label = QLabel("Event Log", self)
        layout.addWidget(self.label)
        layout.addWidget(self.entries)

        session.event_fired.connect(self.add_event)
    def add_event(self, entry):
        log_text = f"{entry.event.value}    {entry.time:.1f}s"
        self.entries.addItem(log_text)
        self.entries.scrollToBottom()



class StatusPanel(QWidget): #state -> mode, order
    def __init__(self, session):
        super().__init__()
        layout = QHBoxLayout(self)
        self.label = QLabel()
        layout.addWidget(self.label) 

        session.state_changed.connect(self.refresh) #when the session sends a new state, 
                                                    # call refresh(state)
        self.refresh(session.state) #displays state before the first user click

    def refresh(self, state: State) -> None:
        if state.order is None:
            mode = state.mode.name
            order_text = f"No order     mode: {mode}"
        else:
            drink = state.order.drink.value
            mode = state.mode.name
            stage = state.order.stage.value.replace("_", " ")
            order_text = f"Drink: {drink} - {stage}   Mode: {mode}"

        self.label.setText(order_text)




class Session(QObject): #Here we start talking to espresso simualtor
    state_changed = Signal(object)
    event_fired = Signal(object) 

    def __init__(self):
        super().__init__()
        self.sim = Simulator(FixedOrderPolicy())    #SIMULATOR INSTANCE 
        self.sim.subscribe(self.on_event)

    def on_event(self, entry, state):
            self.event_fired.emit(entry) #which event was triggered
            self.state_changed.emit(state) #what is a resulting state

    @property
    def state(self) -> State:       #class State: mode, resources, consumables, faults, orders...
        return self.sim.state
    
    def can_inject(self, event: Event)-> bool:  #asks simulator whether event is currently enabled
        return (
            event in E_OBS
            and event not in COMPLETION
            and feasible(self.state, event)
        )

    def inject(self, event: Event) -> None:  #passes event to a simulator => returns STATE of the machine
        if not self.can_inject(event):
            raise ValueError(f"{event} is currently unavailable")
        else:
            self.sim.inject(event)  #puts into queue

            self.sim.step()  #advances simulated time
            #self.sim.run()  #runs all fireable events

    """We have to differ between Simulator methods - already implemented in espresso files
    and Session method which need def inject(self, event). A session method then calls simulator; e.g. 
    self.sim.inject """

    def step(self) -> bool:

        return self.sim.step()




class MainWindow(QWidget):
    def __init__(self, session):
        super().__init__()

        self.main_layout = QVBoxLayout(self)
        self.status_layout = QHBoxLayout()
        self.status_layout.addWidget(StatusPanel(session)) 
        self.action_layout = QVBoxLayout()
        self.action_layout.addWidget(ActionPanel(session))
        self.action_layout.addWidget(EventLogPanel(session))
        
        self.main_layout.addLayout(self.status_layout)
        self.main_layout.addLayout(self.action_layout)
        


    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    my_session = Session()
    window = MainWindow(my_session)
    window.resize(300, 500)
    window.show()
    app.exec()

