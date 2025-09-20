import sys
import cv2
from camera import analyze_cycle
import threading
import json
import atypes.tools as tools
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, 
                             QVBoxLayout, QWidget, QLabel, QSpinBox)

ems = {
    'angry': 0,
    'disgust': 1,
    'fear': 2,
    'happy': 3,
    'neutral': 4,
    'sad': 5,
    'surprise': 6
}

dark_stylesheet = """
        QWidget {
            background-color: #333333;
            color: #FFFFFF;
        }
        QPushButton {
            background-color: #555555;
            border: 1px solid #777777;
            color: #FFFFFF;
            padding: 5px;
            font-size: 14pt;
        }
        QPushButton:hover {
            background-color: #666666;
        }
        QLabel{font-size: 18pt;}
    """

class DynamicWidgetsWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.widgets_count = 0
        self.initUI()
        
    def initUI(self):
        self.dir = sys.argv[1]
        self.setWindowTitle('НиАВ')
        self.showFullScreen()
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.globc = {}
        with open(f'{self.dir}\init.json', encoding='utf8') as f:
            text = f.read()
        self.cap = cv2.VideoCapture(0)

        init_data = json.loads(text)
        print(init_data)
        for param in init_data["params"]:
            self.globc[param["name"]] = {
                "type": param["type"],
                "value": param["value"],
            }

        for i in range(1, 5):
            self.globc[f'em-1cs-{i}'] = { "type": "string", "value": "none" }
            self.globc[f'em-1cs-{i}-count'] = { "type": "number", "value": 0.0 }
            self.globc[f'em-1cs-{i}-sh'] = { "type": "number", "value": 0.0 }

        for em in ems.keys():
            self.globc[f'em-1cs-{em}-mean'] = { "type": "number", "value": 0.0 }
            self.globc[f'em-acs-{em}-mean'] = { "type": "number", "value": 0.0 }

        self.globc[f'em-1cs'] = { "type": "string", "value": "none" }
        self.globc[f'em-1cs-count'] = { "type": "number", "value": 0.0 }
        self.globc[f'em-1cs-sh'] = { "type": "number", "value": 0.0 }
        
        self.globc[f'em-acs'] = { "type": "string", "value": "none" }
        self.globc[f'em-acs-count'] = { "type": "number", "value": 0.0 }
        self.globc[f'em-acs-sh'] = { "type": "number", "value": 0.0 }
        
        self.widgets_container = QWidget()
        self.widgets_layout = QVBoxLayout(self.widgets_container)
        self.main_layout.addWidget(self.widgets_container)
        self.flag = [False]

        self.generate_start_widgets(init_data["first_scene_name"], init_data["description"])

    def generate_start_widgets(self, scene, descr):
        self.clear_widgets()

        widget = QWidget()
        layout = QVBoxLayout(widget)

        label = QLabel(descr, wordWrap=True)
        button = QPushButton(f"Начать!")
        button2 = QPushButton(f"закрыть приложение")
        button2.setStyleSheet("margin-top: 20px solid #777777;")
        
        button.clicked.connect(lambda: self.on_scene_changes(scene))
        button2.clicked.connect(self.close)
        
        layout.addWidget(label)
        layout.addWidget(button)
        layout.addWidget(button2)
        
        self.widgets_layout.addWidget(widget)
    
    def on_scene_changes(self, scene, changes=[]):
        if changes != []:
            pass

        self.clear_widgets()
        with open(f'{self.dir}\{scene}.json', encoding='utf8') as f:
            text = f.read()

        data = json.loads(text)
        if data['cutscene']:
            self.create_cutscene(data)
        else:
            self.create_scene(data)
    
    def next_scene(self, next):
        self.stop_camera()
        for n in next:
            if n["rule"].strip() == "" or tools.calc_statement(n["rule"], self.globc)[0]:
                return self.on_scene_changes(n["next"], n["changes"])

    def create_cutscene(self, data):
        print(*self.globc.items(), sep="\n")

        self.flag[0] = True

        thread = threading.Thread(target=analyze_cycle, args=(self.globc, self.flag, self.cap))
        thread.start()
        self.camera_thread = thread

        widget = QWidget()
        layout = QVBoxLayout(widget)

        label = QLabel(">>> " + data["title"], wordWrap=True)
        layout.addWidget(label)

        button = QPushButton("(далее)")
        button.clicked.connect(lambda: self.next_scene(data["next"]))
        layout.addWidget(button)

        button2 = QPushButton(f"закрыть приложение")
        button2.setStyleSheet("margin-top: 20px solid #777777;")

        button2.clicked.connect(self.close)
        
        layout.addWidget(button2)
        
        self.widgets_layout.addWidget(widget)

    def stop_camera(self):
        if (self.camera_thread == None):
            return
        self.flag[0] = False
        self.camera_thread.join()
        self.camera_thread = None
        print(*self.globc, sep="\n")

    def create_scene(self, data):
        if data['is_derivative']:
            with open(f'{data["parent"]}.json', encoding='utf8') as f:
                text = f.read()

            subdata = json.loads(text)
            for op in subdata["options"]:
                data.append(op)

        widget = QWidget()
        layout = QVBoxLayout(widget)

        label = QLabel(data["title"], wordWrap=True)
        layout.addWidget(label)
        for op in data["options"]:
            if op["show_if"].strip() == "" or tools.calc_statement(op["show_if"], self.globc)[0]:
                button = QPushButton(op["text"])
                button.clicked.connect(lambda: self.on_scene_changes(op["next"], op["changes"]))
                layout.addWidget(button)

        button2 = QPushButton(f"закрыть приложение")
        button2.setStyleSheet("margin-top: 20px solid #777777;")

        button2.clicked.connect(self.close)
        
        layout.addWidget(button2)
        
        self.widgets_layout.addWidget(widget)


    def clear_widgets(self):
        for i in reversed(range(self.widgets_layout.count())):
            widget = self.widgets_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

if __name__ == '__main__':
    assert len(sys.argv) == 2
    app = QApplication(sys.argv)
    app.setStyleSheet(dark_stylesheet)
    window = DynamicWidgetsWindow()
    window.show()
    sys.exit(app.exec_())