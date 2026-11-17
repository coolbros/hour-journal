Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\Agastya\Downloads\HourJournal"
WshShell.Run """C:\Users\Agastya\AppData\Local\Programs\Python\Python312\pythonw.exe"" ""C:\Users\Agastya\Downloads\HourJournal\app.py""", 0, False
