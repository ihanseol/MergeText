# MergeText

MergeText is a small Tkinter app for selecting multiple text files, previewing
their merged contents, and saving the result as a single text file.

## Run

```powershell
python main.py
```

## Executable

```powershell
.\dist\MergeText.exe
```

## Test

```powershell
python -m unittest tests.test_core -v
```

## Behavior

- Click `Add Files` and choose multiple files.
- Text files appear in the left list; binary files are skipped.
- Select files in the left list and click `Remove Selected` to remove them.
- The merged text appears in the internal text window.
- Click a file in the left list to show that file's content in the text window.
- Click `Merge` to save the preview as `merged.txt` or another file name.
- `Merge` always saves all selected files, even if the text window is currently
  showing one clicked file.
- Files are merged in the order returned by the file picker.
- UTF-8, UTF-8 BOM, and CP949 text files are supported.
- The UI uses Consolas 10.
