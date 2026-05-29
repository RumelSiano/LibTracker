import sys
import os
import traceback
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer, QRect
from PyQt6.QtGui import QFont
from config.ui_theme import APP_FONT_FAMILY
from views.login_view import LoginPage
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication
QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)

def main():
    # Set platform plugin for Qt
    os.environ['QT_QPA_PLATFORM'] = 'windows'
    print(f"Setting QT_QPA_PLATFORM to: {os.environ.get('QT_QPA_PLATFORM', 'Not Set')}")
    
    print("Creating QApplication...")

    app = QApplication(sys.argv)
    app.setApplicationName("LibTracker")
    app.setStyle('Fusion')  # Use Fusion style for better compatibility
    app.setFont(QFont(APP_FONT_FAMILY, 10))
    print("QApplication created successfully")

    # Load style file
    try:
        print("Loading style file...")
        with open("style.qss", "r") as f:
            app.setStyleSheet(f.read())
        print("Style loaded successfully")
    except FileNotFoundError:
        print("Warning: style.qss file not found. Using default styles.")
    except Exception as e:
        print(f"Error loading style file: {e}")

    try:
        print("Creating login page...")
        login_page = LoginPage()
        
        # Position window on screen
        print("Positioning window on screen...")
        screen_geometry = app.primaryScreen().geometry()
        x = (screen_geometry.width() - login_page.width()) // 2
        y = (screen_geometry.height() - login_page.height()) // 2
        login_page.move(x, y)
        
        # Use timer to show window after a short delay
        def show_window():
            print("Showing login window...")
            login_page.show()
            login_page.raise_()  # Bring window to front
            login_page.activateWindow()  # Give it keyboard focus
            print("Window should now be visible")
        
        print("Setting up window display timer...")
        QTimer.singleShot(100, show_window)
        
        print("Starting application event loop...")
        return app.exec()
    except Exception as e:
        print(f"Error in main: {e}")
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    print("=" * 60)
    print("LibTracker Application Starting")
    print("=" * 60)
    
    try:
        result = main()
        sys.exit(result)
    except Exception as e:
        print(f"Unhandled exception: {e}")
        traceback.print_exc()
        print("\nPress Enter to exit...")
        input()
        sys.exit(1)
