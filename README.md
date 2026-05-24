Python 3.12.10
cd bci_desktop\
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
source .venv/bin/activate   # Linux / macOS
.venv\Scripts\activate      # Windows
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m app.main