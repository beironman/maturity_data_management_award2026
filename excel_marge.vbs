'コマンドプロンプトなら、
'cscript merge_excel.vbs

Set xl = CreateObject("Excel.Application")
xl.Visible = False

Set wbNew = xl.Workbooks.Add
'wbNew.Worksheets(1).Delete

Set fso = CreateObject("Scripting.FileSystemObject")
' フォルダ指定
'Set folder = fso.GetFolder("C:\path\to\folder")
' VBS自身が置かれているフォルダ
folderPath = fso.GetParentFolderName(WScript.ScriptFullName)
Set folder = fso.GetFolder(folderPath)

For Each file In folder.Files
    If LCase(fso.GetExtensionName(file.Name)) = "xlsx" Then
        Set wbSrc = xl.Workbooks.Open(file.Path)
        'wbSrc.Worksheets(1).Copy After:=wbNew.Sheets(wbNew.Sheets.Count)
        Call wbSrc.Worksheets(1).Copy(, wbNew.Sheets(wbNew.Sheets.Count))
        wbNew.Sheets(wbNew.Sheets.Count).Name = fso.GetBaseName(file.Name)
        wbSrc.Close False
    End If
Next

' フォルダ指定
'wbNew.SaveAs "C:\path\to\folder\merged.xlsx"
' VBS自身が置かれているフォルダ
wbNew.SaveAs fso.BuildPath(folderPath, "merged.xlsx")
wbNew.Close
xl.Quit
