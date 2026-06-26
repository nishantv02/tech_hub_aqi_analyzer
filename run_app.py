import os
import sys
import streamlit.web.cli as stcli

def main():
    # PyInstaller creates a temp folder and stores path in _MEIPASS
    if getattr(sys, 'frozen', False):
        application_path = sys._MEIPASS
    else:
        application_path = os.path.dirname(os.path.abspath(__file__))
        
    app_path = os.path.join(application_path, 'app.py')
    
    sys.argv = ["streamlit", "run", app_path, "--server.headless=true", "--global.developmentMode=false"]
    sys.exit(stcli.main())

if __name__ == "__main__":
    main()
