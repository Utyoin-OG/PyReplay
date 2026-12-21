Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
base = fso.GetParentFolderName(WScript.ScriptFullName)
parentDir = fso.GetParentFolderName(base)
pyw = base & "\.venv\Scripts\pythonw.exe"
If Not fso.FileExists(pyw) Then pyw = parentDir & "\.venv\Scripts\pythonw.exe"
If Not fso.FileExists(pyw) Then pyw = "pythonw.exe"
cmd = """" & pyw & """ -B """ & base & "\server.py"" --open"
sh.Run cmd, 0, False
