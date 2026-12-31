import sys

from PySide6.QtWidgets import QPushButton, QVBoxLayout, QHBoxLayout, QLabel, QWidget, QApplication
from PySide6.QtWidgets import QListWidget, QGroupBox, QFormLayout, QComboBox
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

class TimeBar(QWidget):
    def __init__(self, session):
        super().__init__()
        layout = QHBoxLayout(self)
        self.session = session
        self.label = QLabel("Simulation mode") 
        layout.addWidget(self.label)

        self.sim_mode = QComboBox()
        self.sim_mode.addItem("RUN", "run")
        self.sim_mode.addItem("STEP", "step")
        self.sim_mode.setCurrentIndex(0)  # Run is the default
        layout.addWidget(self.sim_mode)

        self.sim_mode.currentIndexChanged.connect(self.mode_changed)

    def mode_changed(self, index):
        self.session.change_sim_mode(self.sim_mode.currentData())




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
        self.setFixedSize(220, 140) 
        layout = QHBoxLayout(self)
        self.label = QLabel()
        layout.addWidget(self.label) 

        session.state_changed.connect(self.refresh) #when the session sends a new state, 
                                                    # call refresh(state)
        self.refresh(session.state) #displays state before the first user click

    def refresh(self, state: State) -> None:
        if state.order is None:
            mode = state.mode.name
            order_text = "No order"
        else:
            drink = state.order.drink.value
            stage = state.order.stage.value.replace("_", " ")
            order_text = f"Order: {drink} ·  {stage}"
        faults = ", ".join(sorted(fault.value for fault in state.faults))
        #state.faults - frozenset

        self.label.setText(
            f"STATUS\n"
            f"{order_text}\n"
            f"Faults: {faults}")

class MachinePanel(QWidget):
    def __init__(self, session):
        super().__init__()
        self.values = {}

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("MACHINE"))
        form = QFormLayout()    #label-value rows
        layout.addLayout(form)

        for resource in ("Boiler", "Grinder", "Pump", "Steamer", "Brew unit", "Cup"):
            value = QLabel()    #blank
            self.values[resource] = value
            form.addRow(resource, value)

        session.state_changed.connect(self.refresh)
        self.refresh(session.state)

    def refresh(self, state: State) -> None:    #current state of the resource
        resources = state.resources

        for label, value in self.values.items():
            attribute = label.lower().replace(" ", "_")
            value.setText(getattr(resources, attribute).name)
        #resource's state, ex. IDLE, ABSENT, BREW



class Session(QObject): #Here we start talking to espresso simualtor
    state_changed = Signal(object)  #a signal carrying State object
                                    #When the session emits the signal
                                    # Qt calls that method with the emitted state
    event_fired = Signal(object) 

    def __init__(self):
        super().__init__()
        self.sim = Simulator(FixedOrderPolicy())    #SIMULATOR INSTANCE 
        self.sim.subscribe(self.on_event)
        self.sim_mode = "run"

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

    def change_sim_mode(self, sim_mode: str) -> None:
            if sim_mode not in ("run", "step"):
                raise ValueError(f"unknown simulation mode: {sim_mode}")
            self.sim_mode = sim_mode
    

    def inject(self, event: Event) -> None:  #passes event to a simulator => returns STATE of the machine
        if not self.can_inject(event):
            raise ValueError(f"{event} is currently unavailable")

        
        self.sim.inject(event)  #puts into queue
        if self.sim_mode == "step":
            self.sim.step()  #advances simulated time
        elif self.sim_mode == "run":
            self.sim.run()  #runs all fireable events

        

    """We have to differ between Simulator methods - already implemented in espresso files
    and Session method which need def inject(self, event). A session method then calls simulator; e.g. 
    self.sim.inject """

    def step(self) -> bool:

        return self.sim.step()




class MainWindow(QWidget):
    def __init__(self, session):
        super().__init__()

        main_layout = QVBoxLayout(self)
        columns = QHBoxLayout()
        columns.addWidget(StatusPanel(session))
        columns.addWidget(MachinePanel(session))
        columns.addWidget(EventLogPanel(session), 2)
        main_layout.addWidget(TimeBar(session))
        main_layout.addLayout(columns, 1)
        main_layout.addWidget(ActionPanel(session))

        """self.status_layout = QHBoxLayout()
        self.status_layout.addWidget(StatusPanel(session)) 
        self.action_layout = QVBoxLayout()
        self.action_layout.addWidget(ActionPanel(session))
        self.action_layout.addWidget(EventLogPanel(session))
        
        self.main_layout.addLayout(self.status_layout)
        self.main_layout.addLayout(self.action_layout)"""
        


    
if __name__ == "__main__":
    app = QApplication(sys.argv)
    my_session = Session()
    window = MainWindow(my_session)
    window.setFixedSize(1000, 650)
    window.show()
    app.exec()


#About time measurement
"""There are two different clocks:
- simulator time (sim.time)
starts it at 0;
step() moves it to the next event’s scheduled time
and run(until=...) can advance it to a target. 
- Qt/wall time
actual wall seconds elapse. However it can be speeded up by a factor 5, 20."""