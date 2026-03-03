# Sprint2.11.14: _inbox and predictable paths

Коротко: если PowerShell говорит PathNotFound — файла нет в ожидаемой точке.  
В Kashka v2.11 канон теперь простой: **все ZIP/SHA кладём только в `_inbox`**.

## 0) Где лежит _inbox
Windows: `C:\PROJECTS\Kashka\_inbox`  
Linux/macOS: `~/PROJECTS/Kashka/_inbox`

---

# FAQ: пути и оболочки (PowerShell vs bash)

Важно (PowerShell): строки вида `PS C:\...>` — это приглашение оболочки. В команды их не включают.

## 1) PowerShell: почему `cd ~/PROJECTS/...` не работает

В **Windows PowerShell** `~` разворачивается в **домашнюю папку пользователя Windows**, т.е. обычно в `C:\Users\<User>`.  
Если проект живёт в `C:\PROJECTS\Kashka`, то путь `~/PROJECTS/Kashka/...` **не существует** (это не WSL и не bash).

Канон для Windows:
```powershell
cd C:\PROJECTS\Kashka
cd .\Kashka_2_11_Sprint_12
```

## 2) bash: `~/PROJECTS/...` — это нормально

В Linux/macOS `~` указывает на `$HOME`. Канон для bash:
```bash
cd ~/PROJECTS/Kashka
cd ./Kashka_2_11_Sprint_12
```

## 3) Общий venv: где он и почему так

По регламенту:
- единый venv: `C:\PROJECTS\Kashka\.venv`
- внутри папок спринтов `.venv` **не создаём**.

Это снижает шанс «мусора» в дереве спринта и ускоряет переключение между спринтами.
