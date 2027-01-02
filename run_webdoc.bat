call ".\.venv\Scripts\Activate.bat"
start "" http://127.0.0.1:8000/ && sphinx-autobuild .\docs .\docs\_build 
