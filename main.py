import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from game_controller import GameController

def main():
    app = QApplication(sys.argv)
    
    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)
    
    game = GameController()
    game.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
