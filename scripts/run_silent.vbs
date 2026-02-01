Set WshShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' ============================================
' PROJECT PATH - Uses environment variable for portability
' ============================================
ProjectDir = WshShell.ExpandEnvironmentStrings("%USERPROFILE%") & "\Documents\python Projects\Battery Notification"

' Log file in project directory
LogFile = ProjectDir & "\vbs_log.txt"

' Log the attempt
On Error Resume Next
Set objLog = objFSO.OpenTextFile(LogFile, 8, True)
If Err.Number = 0 Then
    objLog.WriteLine Now & " - VBS Started (from Startup folder)"
    objLog.WriteLine Now & " - Project Directory: " & ProjectDir
    objLog.Close
End If
On Error Goto 0

' Build the batch file path
BatchFile = ProjectDir & "\scripts\run.bat"

' Check if batch file exists before running
If objFSO.FileExists(BatchFile) Then
    ' Log success
    On Error Resume Next
    Set objLog = objFSO.OpenTextFile(LogFile, 8, True)
    If Err.Number = 0 Then
        objLog.WriteLine Now & " - Batch file found, executing..."
        objLog.Close
    End If
    On Error Goto 0
    
    ' Run the batch file invisibly (0 = hidden window)
    WshShell.Run Chr(34) & BatchFile & Chr(34), 0, False
Else
    ' Log error if file not found
    On Error Resume Next
    Set objLog = objFSO.OpenTextFile(LogFile, 8, True)
    If Err.Number = 0 Then
        objLog.WriteLine Now & " - ERROR: Batch file not found at: " & BatchFile
        objLog.Close
    End If
    On Error Goto 0
    
    ' Show error message to user
    MsgBox "Error: Cannot find scripts\run.bat" & vbCrLf & _
           "Expected location: " & BatchFile & vbCrLf & vbCrLf & _
           "Please verify the project folder exists at:" & vbCrLf & _
           ProjectDir, _
           vbCritical, "Battery Notification Error"
End If

Set WshShell = Nothing
Set objFSO = Nothing