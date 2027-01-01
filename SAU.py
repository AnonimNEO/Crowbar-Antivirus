# Данное Свободное Программное Обеспечение распространяется по лицензии GPL-3.0-only или GPL-3.0-or-later
# Вы имеете право копировать, изменять, распространять, взимать плату за физический акт передачи копии, и вы можете по своему усмотрению предлагать гарантийную защиту в обмен на плату
# ДЛЯ ИСПОЛЬЗОВАНИЯ ДАННОГО СВОБОДНОГО ПРОГРАММНОГО ОБЕСПЕЧЕНИЯ, ВАМ НЕ ТРЕБУЕТСЯ ПРИНЯТИЕ ЛИЦЕНЗИИ Gnu GPL v3.0 или более поздней версии
# В СЛУЧАЕ РАСПРОСТРАНЕНИЯ ОРИГИНАЛЬНОЙ ПРОГРАММЫ И/ИЛИ МОДЕРНИЗИРОВАННОЙ ВЕРСИИ И/ИЛИ ИСПОЛЬЗОВАНИЕ ИСХОДНИКОВ В СВОЕЙ ПРОГРАММЕ, ВЫ ОБЯЗАНЫ ЗАДОКУМЕНТИРОВАТЬ ВСЕ ИЗМЕНЕНИЯ В КОДЕ И ПРЕДОСТАВИТЬ ПОЛЬЗОВАТЕЛЯМ ВОЗМОЖНОСТЬ ПОЛУЧИТЬ ИСХОДНИКИ ВАШЕЙ КОПИИ ПРОГРАММЫ, А ТАКЖЕ УКАЗАТЬ АВТОРСТВО ДАННОГО ПРОГРАММНОГО ОБЕСПЕЧЕНИЯ
# ПРИ РАСПРОСТРАНЕНИИ ПРОГРАММЫ ВЫ ОБЯЗАНЫ ПРЕДОСТАВИТЬ ВСЕ ТЕЖЕ ПРАВА ПОЛЬЗОВАТЕЛЮ ЧТО И МЫ ВАМ, А ТАКЖЕ ЛИЦЕНЗИЯ GPL v3
# Прочитать полную версию лицензии вы можете по ссылке Фонда Свободного Программного Обеспечения - https://www.gnu.org/licenses/gpl-3.0.html
# Или в файле COPYING.txt в архиве с установщиком
# Copyleft 🄯 NEO Organization, Departament K 2024 - 2027
# Coded by AnonimNEO (Github or Codeberg)

# Интерфейс
from tkinter import ttk, filedialog, messagebox, simpledialog
import tkinter as tk
# Дата и Время
from datetime import datetime
# Работа с реестром
import winreg
# Работа с Файлами
import win32com.client
import shutil
import os
# Работа с Архивами
import zipfile
# Работа с выражениями
import ast
import re
# Установка Python и библиотек
import subprocess
import tempfile
import urllib.request
# Логирование
try:
    from OF import Logger
    logger = Logger()
except:
    from loguru import logger
import threading

# Чтение конфига
import config
from config import THEME, DEFAULT_THEME, PROGRAM_AUTHENTICATION_CLYTH
from languages import l
# Запуск команд
from OF import run_command, apply_global_theme
# Случайные заголовки
from RS import RS
import sys
import importlib.util
SETTINGS_AND_UPDATE_VERSION = "1.5.9 Beta"

PYTHON_VERSION = "3.12.10"
PYTHON_LIBRARIES = ["pywin32", "loguru", "nuitka", "psutil", "pystray", "ordered-set", "watchdog", "cryptography"]
PYTHON_NAME_RE = re.compile(r"^Python 3(\.\d+)*(\s|$)")
F_COMMENT_RE = re.compile(r"""^#\s*(f(['"]).*\2)\s*$""")
ASSIGN_RE = re.compile(r"^([A-Za-z_]\w*)\s*=")
SETTINGS_BACKUP_PREFIX = "crowbar_settings"

def get_base_dir():
    if getattr(sys, "frozen", False) or "__compiled__" in globals():
        return os.path.dirname(os.path.abspath(sys.argv[0]))
    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()
CONFIG_PATH = os.path.join(BASE_DIR, "config.py")

def config_exists():
    return os.path.isfile(CONFIG_PATH)



def get_python_target_dir(arch):
    major, minor = PYTHON_VERSION.split(".")[:2]
    return f"C:\\Python{major}{minor}-{arch}"



def get_python_download_url(arch):
    file_name = f"python-{PYTHON_VERSION}-amd64.exe" if arch == "x64" else f"python-{PYTHON_VERSION}.exe"
    return f"https://www.python.org/ftp/python/{PYTHON_VERSION}/{file_name}"



def python_installed():
    """Проверяет наличие любого установленного Python 3.x"""
    # Каталоги установки, которые использует программа
    for arch in ("x64", "x32"):
        if os.path.isfile(os.path.join(get_python_target_dir(arch), "python.exe")):
            return True

    # Записи об установленных программах в реестре
    uninstall_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    views = [winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
             winreg.KEY_READ | winreg.KEY_WOW64_32KEY]
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for access in views:
            try:
                root = winreg.OpenKey(hive, uninstall_path, 0, access)
            except:
                continue
            with root:
                index = 0
                while True:
                    try:
                        sub_name = winreg.EnumKey(root, index)
                    except:
                        break
                    index += 1
                    try:
                        with winreg.OpenKey(root, sub_name, 0, access) as item:
                            name, _ = winreg.QueryValueEx(item, "DisplayName")
                    except:
                        continue
                    if PYTHON_NAME_RE.match(name):
                        return True
    return False



def install_python(arch):
    # Проверка до скачивания
    if python_installed():
        msg = f'Python 3.x {l("already_installed", SAU_LOCALIZATION)}'
        logger.info(f'SAU - {msg}')
        gui.after(0, lambda: messagebox.showinfo("SAU", msg))
        return None

    url = get_python_download_url(arch)
    target_dir = get_python_target_dir(arch)
    installer_path = os.path.join(tempfile.gettempdir(), f"python-{PYTHON_VERSION}-{arch}.exe")

    logger.info(f'SAU - {l("download_start", SAU_LOCALIZATION)} Python {PYTHON_VERSION} {arch}: {url}')
    try:
        urllib.request.urlretrieve(url, installer_path)

        args = [
            installer_path,
            "/quiet",
            "InstallAllUsers=1",
            "PrependPath=1",
            "Include_pip=1",
            f"TargetDir={target_dir}",
        ]
        logger.info(f'SAU - {l("installation", SAU_LOCALIZATION)} Python {arch} {l("in", SAU_LOCALIZATION)} {target_dir}')
        result = subprocess.run(args, capture_output=True, text=True,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode != 0:
            raise RuntimeError(f'{l("exit_code", SAU_LOCALIZATION)} {result.returncode}')
    finally:
        if os.path.exists(installer_path):
            os.remove(installer_path)

    python_exe = os.path.join(target_dir, "python.exe")
    if not os.path.isfile(python_exe):
        raise RuntimeError(f'{l("file_not_found", SAU_LOCALIZATION)} {python_exe}')
    return python_exe



def get_python_exe():
    found = shutil.which("python")
    if found:
        return found
    for arch in ("x64", "x32"):
        candidate = os.path.join(get_python_target_dir(arch), "python.exe")
        if os.path.isfile(candidate):
            return candidate
    raise RuntimeError(f'Python {l("not_found_install_first", SAU_LOCALIZATION)} Python.')



def install_library():
    python_exe = get_python_exe()
    cmd = [python_exe, "-m", "pip", "install", "--upgrade", *PYTHON_LIBRARIES]
    logger.info(f'SAU - {l("installing_libraries", SAU_LOCALIZATION)}: {" ".join(PYTHON_LIBRARIES)}')
    result = subprocess.run(cmd, capture_output=True, text=True,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode != 0:
        logger.error(result.stderr)
        raise RuntimeError(f'pip {l("exit_code", SAU_LOCALIZATION)} {result.returncode}')
    return True



def run_in_background(gui, task, on_done):
    def worker():
        try:
            result = task()
            gui.after(0, lambda r=result: on_done(True, r))
        except Exception as e:
            error_text = str(e)
            logger.exception(f'SAU - {l("background_error", SAU_LOCALIZATION)}')
            gui.after(0, lambda t=error_text: on_done(False, t))

    threading.Thread(target=worker, daemon=True).start()



def compiling_crowbar():
    global COMPILING_COMMAND
    logger.info(f'{l("launch", SAU_LOCALIZATION)} {l("compilations", SAU_LOCALIZATION)}...\n{l("launch", SAU_LOCALIZATION)} {l("commands", SAU_LOCALIZATION)}: {COMPILING_COMMAND}')
    result = run_command(COMPILING_COMMAND)
    if result == 0:
        logger.success(l("t_compilation_is_finish", SAU_LOCALIZATION))
        return True
    else:
        logger.error(f'{l("command_end_with_code", SAU_LOCALIZATION)}: {result}')
        return False



def save_settings(settings_data, config_comments=None):
    if config_comments is None:
        config_comments = {} # Если комментарии не переданы, используем пустой словарь

    try:
        with open("config.py", "w", encoding="utf-8") as config_file:
            for key, value in settings_data.items():
                # Записываем комментарий, если он есть
                comment = config_comments.get(key)
                if comment:
                    # Комментарии всегда должны начинаться с "# "
                    config_file.write(f"# {comment}\n")

                # Записываем саму переменную
                if isinstance(value, (list, dict, set)):
                    # Используем repr для точного строкового представления сложных объектов
                    config_file.write(f"{key} = {repr(value)}\n")
                else:
                    # Используем repr для точного строкового представления всех остальных типов
                    config_file.write(f"{key} = {repr(value)}\n")

                # Добавляем пустую строку для лучшей читаемости
                config_file.write("\n")

        logger.success(f'SAU - {l("setting_saved_in", SAU_LOCALIZATION)} config.py')
        return True
    except Exception as e:
        logger.exception(f'SAU - {l("settings_save_error", SAU_LOCALIZATION)}')
        messagebox.showerror(RS(), l("settings_save_error", SAU_LOCALIZATION))
        return False



def backup_settings(export=False):
    if not config_exists():
        msg = f'{l("not_found", SAU_LOCALIZATION)}: config.py'
        logger.warning(f'SAU - {msg}')
        if export:
            messagebox.showwarning(RS(), msg)
        return None
    try:
        global SETTINGS_BACKUP_PREFIX
        backup_filename = f"{SETTINGS_BACKUP_PREFIX}{datetime.now().strftime('%d%m%Y_%H%M%S')}.py"
        backup_filepath = os.path.join(os.path.expanduser("~"), "Desktop", backup_filename)
        shutil.copy(CONFIG_PATH, backup_filepath)

        logger.info(f'SAU - {l("settings_backup_created_ob_path", SAU_LOCALIZATION)}: {backup_filepath}')

        if export:
            messagebox.showinfo(RS(), f'{l("settings_export_success", SAU_LOCALIZATION)} {backup_filepath}')

        return backup_filepath
    except Exception as e:
        logger.exception(f'SAU - {l("settings_backup_created_error", SAU_LOCALIZATION)}')
        messagebox.showerror(RS(), l("settings_backup_created_error", SAU_LOCALIZATION))
        if export:
            messagebox.showerror(RS(), f'{l("settings_export_error", SAU_LOCALIZATION)}:\n{e}')
        return 0



def extract_archive(ARCHIVE_PATH):
    try:
        if not os.path.exists(ARCHIVE_PATH):
            comment = f'SAU - {l("archive", SAU_LOCALIZATION)} {ARCHIVE_PATH} {l("not_found", SAU_LOCALIZATION)}.\n{l("not_compilation", SAU_LOCALIZATION)}.'
            logger.error(comment)
            messagebox.showerror(RS(), comment)
            return False

        with zipfile.ZipFile(ARCHIVE_PATH, "r") as zip_ref:
            zip_ref.extractall("", pwd=ARCHIVE_PASSWORD)
        logger.info(f'SAU - {l("archive", SAU_LOCALIZATION)} {ARCHIVE_PATH} {l("success_unpacked", SAU_LOCALIZATION)}')
        return True
    except zipfile.BadZipFile:
        logger.error(f'SAU - {l("bad_archive", SAU_LOCALIZATION)}')
        messagebox.showerror(RS(), l("bad_archive", SAU_LOCALIZATION))
        return False
    except Exception as e:
        logger.exception(f'SAU - {l("unpacked_archive_error", SAU_LOCALIZATION)}')
        messagebox.showerror(RS(), l("unpacked_archive_error", SAU_LOCALIZATION))
        return False



def move_all_files(src_folder, dest_folder):
    try:
        for item in os.listdir(src_folder):
            src_path = os.path.join(src_folder, item)
            dest_path = os.path.join(dest_folder, item)
            if os.path.isdir(src_path):
                shutil.copytree(src_path, dest_path)
            else:
                shutil.move(src_path, dest_path)
        logger.info(f'SAU - {l("content", SAU_LOCALIZATION)} {src_folder} {l("moved")} {l("in")} {dest_folder}.')
    except Exception as e:
        logger.exception(f'SAU - {l("moved_error", SAU_LOCALIZATION)}')



def build_compiling_command(program_name, icon_path=""):
    base = "python -m nuitka --follow-imports --standalone --windows-console-mode=disable --onefile --enable-plugin=tk-inter"
    icon_part = f' --windows-icon-from-ico="{icon_path}"' if icon_path else ""
    return f"{base}{icon_part} --lto=no --mingw64 {program_name}.py"



def copy_files(image_dest_dir, exe_dest_path):
    if image_dest_dir:
        move_all_files("info_image\\", image_dest_dir)

    if not exe_dest_path:
        return False

    try:
        shutil.copy(f"{PROGRAM_NAME}.exe", exe_dest_path)
    except PermissionError as e:
        comment = f'SAU - {l("permission_error", SAU_LOCALIZATION)} {l("for_copy", SAU_LOCALIZATION)} {PROGRAM_NAME}.exe'
        logger.error(f"{comment}: {e}")
        messagebox.showwarning(RS(), comment)
        return False
    except FileNotFoundError as e:
        comment = f'SAU - {l("file_not_found", SAU_LOCALIZATION)} {PROGRAM_NAME}.exe'
        logger.error(f"{comment}: {e}")
        messagebox.showwarning(RS(), comment)
        return False
    except Exception:
        logger.exception(f'SAU - {l("copy_error", SAU_LOCALIZATION)}')
        messagebox.showerror(RS(), f'{l("copy_error", SAU_LOCALIZATION)} {PROGRAM_NAME}.exe\n{l("copy_exe_error", SAU_LOCALIZATION)}.')
        return False

    return True



def create_lnk(target_path, shortcut_name):
    try:
        desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

        shortcut_path = os.path.join(desktop_path, f"{shortcut_name}.lnk")

        shell = win32com.client.Dispatch("WScript.Shell")

        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.TargetPath = target_path
        shortcut.WorkingDirectory = os.path.dirname(target_path) # Рабочий каталог ярлыка
        shortcut.save()

        logger.info(f'SAU - {l("create_lnk_success", SAU_LOCALIZATION)}.')
    except Exception as e:
        logger.exception(f'SAU - {l("create_lnk_error", SAU_LOCALIZATION)}')



def add_to_autorun(target_path):
    try:
        registry_key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, "SOFTWARE\\Microsoft\\Windows NT\\CurrentVersion\\Winlogon\\", 0, winreg.KEY_WRITE)

        winreg.SetValueEx(registry_key, "Userinit", 0, winreg.REG_SZ, f"C:\\Windows\\System32\\userinit.exe, {target_path}")

        winreg.CloseKey(registry_key)
        logger.info(f'{l("meaning", SAU_LOCALIZATION)} Userinit {l("successfully_changed_to", SAU_LOCALIZATION)} C:\\Windows\\System32\\userinit.exe, {target_path}')

        return True
    except Exception as e:
        logger.exception(f'SAU - {l("add_to_autorun_error", SAU_LOCALIZATION)}')
        return False



def preparing_for_recompilation(settings_data, config_comments):
    backup_filepath = backup_settings()
    if not backup_filepath:
        return False

    if not save_settings(settings_data, config_comments):
        return False

    if not extract_archive(ARCHIVE_PATH):
        return False

    try:
        if os.path.exists("T.py"):
            os.rename("T.py", f"{PROGRAM_NAME}.py")
            logger.info(f'SAU - T.py {l("renamed", SAU_LOCALIZATION)} -> {PROGRAM_NAME}.py')
        else:
            logger.error(f'SAU - {l("file", SAU_LOCALIZATION)} T.py {l("not_found", SAU_LOCALIZATION)} {l("renamed", SAU_LOCALIZATION)}.')
    except Exception as e:
        raise Exception(f'SAU - {l("error", SAU_LOCALIZATION)} {l("when_renaming", SAU_LOCALIZATION)} {l("file2", SAU_LOCALIZATION)}:\n{e}')

    if not compiling_crowbar():
        return False

    if not copy_files():
        return False

    create_lnk(path_to_copy, RS())

    if messagebox.askyesno(RS(), l("add_program_to_autorun", SAU_LOCALIZATION)):
        if not add_to_autorun(path_to_copy):
            messagebox.showerror(RS(), f'{l("add_program_to_autorun_error", SAU_LOCALIZATION)}\n{e}')

    return True



def validate_path(path):
    if not isinstance(path, str):
        return False, l("path_must_string", SAU_LOCALIZATION)
    return True, ""



def validate_int_with_limit(value, max_value):
    try:
        num = int(value)
        if 1 <= num <= max_value:
            return True, ""
        else:
            return False, f'{l("number_must_be_1_to", SAU_LOCALIZATION)} {max_value}.'
    except ValueError:
        return False, l("enter_number", SAU_LOCALIZATION)



def validate_string_list(value):
    if not isinstance(value, str):
        return False, l("enter_string", SAU_LOCALIZATION)

    s = value.strip()
    if not s:
        return False, l("field_cannot_be_empty", SAU_LOCALIZATION)

    # Проверка базовых скобок
    if not ((s.startswith("[") and s.endswith("]")) or
            (s.startswith("(") and s.endswith(")")) or
            (s.startswith("{") and s.endswith("}"))):
        return False, f'{l("use", SAU_LOCALIZATION)}: ["а"], ("а",), {1,2}, {"k":"v"}'

    try:
        # Пытаемся безопасно превратить строку в объект Python
        parsed = ast.literal_eval(s)

        # Проверяем, что результат — один из ожидаемых коллекций
        if isinstance(parsed, (list, tuple, set, dict)):
            return True, ""
        return False, l("must_list", SAU_LOCALIZATION)

    except (SyntaxError, ValueError) as e:
        return False, f'{l("syntaxis_error", SAU_LOCALIZATION)}: {e}'
    except Exception as e:
        return False, f'{l("invalid_format", SAU_LOCALIZATION)}: {e}'



def validate_string(value):
    if not isinstance(value, str):
        return False, l("enter_string", SAU_LOCALIZATION)
    return True, ""



def validate_dict_config(value):
    if not isinstance(value, dict):
        return False, l("must_be_dictionary", SAU_LOCALIZATION)
    if "type" not in value:
        return False, f'{l("dictionary_must_contain_key", SAU_LOCALIZATION)} "type"!'
    return True, ""



def create_input_widget(frame, variable_name, variable_type, default_value, row_num):
    label = ttk.Label(frame, text=variable_name)
    label.grid(row=row_num, column=0, padx=3, pady=1, sticky=tk.W)

    # Валидация будет использоваться только в Entry, но ее нужно определить
    validation_command = frame.register(lambda P, var_type=variable_type: validate_path(var_type))

    # row_increment - переменная для отслеживания, сколько строк занял виджет (обычно 1, но 2, если есть метка ошибки снизу)
    row_increment = 1

    # Инициализируем переменные, которые будут возвращены
    var = tk.StringVar(value=str(default_value) if variable_type in ("bool", "int") else default_value)
    widget = None
    column_span = 1 # По умолчанию 1, для str_path

    if variable_type == "bool":
        var.set(str(default_value))
        widget = ttk.Combobox(frame, textvariable=var, values=["True", "False"], state="readonly")
        column_span = 2

    elif variable_type == "int":
        var.set(str(default_value))
        widget = ttk.Entry(frame, textvariable=var, validate="key", validatecommand=(validation_command, "%P"))
        column_span = 2

    elif variable_type == "str_path":
        var.set(default_value)
        widget = ttk.Entry(frame, textvariable=var, validate="key", validatecommand=(validation_command, "%P"))

        def browse_path():
            path = filedialog.askdirectory()
            if path:
                var.set(path)

        # Кнопка "Обзор" занимает столбец 2
        browse_button = ttk.Button(frame, text=l("review", SAU_LOCALIZATION), command=browse_path)
        browse_button.grid(row=row_num, column=2, padx=3, pady=1)

    elif variable_type == "str_list":
        var.set(str(default_value))
        widget = ttk.Entry(frame, textvariable=var, validate="key", validatecommand=(validation_command, "%P"))
        column_span = 2

    elif variable_type == "dict":
        var.set(str(default_value))
        widget = ttk.Entry(frame, textvariable=var, validate="key", validatecommand=(validation_command, "%P"))
        column_span = 2

    else:
        var.set(default_value)
        widget = ttk.Entry(frame, textvariable=var, validate="key", validatecommand=(validation_command, "%P"))
        column_span = 2

    if widget:
        widget.grid(row=row_num, column=1, padx=3, pady=1, sticky=tk.EW, columnspan=column_span)

    # Создание метки ошибки
    error_label = ttk.Label(frame, text="", foreground="red")

    if column_span == 2:
        error_label.grid(row=row_num + 1, column=1, columnspan=2, padx=3, sticky=tk.W)
        row_increment = 2
    else:
        # Если поле ввода занимает только столбец 1 (т.е. есть кнопка "Обзор"), то метку ошибки размещаем в столбце 2 (на той же строке)
        error_label.grid(row=row_num, column=2, padx=3, pady=1, sticky=tk.W)
        row_increment = 1 # Виджет занял одну строку

    return var, widget, error_label, row_increment



def _localize(key, *args):
    return l(key, SAU_LOCALIZATION)

def read_config():
    """Возвращает {имя_переменной: текст_для_интерфейса}. Если config.py нет, возвращает {}."""
    if not config_exists():
        logger.warning(f'SAU - {l("not_found", SAU_LOCALIZATION)}: config.py')
        return {}
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            lines = [line.rstrip("\n") for line in f]
    except OSError:
        logger.exception(f'SAU - {l("error", SAU_LOCALIZATION)}')
        return {}

    result = {}
    for i, line in enumerate(lines):
        match = ASSIGN_RE.match(line)
        if not match:
            continue
        name = match.group(1)

        block = []
        j = i - 1
        while j >= 0 and lines[j].lstrip().startswith("#"):
            block.insert(0, lines[j].strip())
            j -= 1

        text = ""
        for comment in reversed(block):
            f_match = F_COMMENT_RE.match(comment)
            if f_match:
                try:
                    text = eval(f_match.group(1), {"__builtins__": {}, "l": _localize}, {})
                except Exception:
                    logger.exception(f'SAU - {l("error", SAU_LOCALIZATION)}')
                    text = l("error", SAU_LOCALIZATION)
                break

        result[name] = text or name
    return result



def crowbar_settings(current_theme):
    SAU_GUI = tk.Tk()
    SAU_GUI.title(RS())
    SAU_GUI.geometry("450x550")

    SAU_GUI.focus_set()

    apply_global_theme(SAU_GUI, current_theme)

    main_frame = ttk.Frame(SAU_GUI)
    main_frame.pack(fill="both", expand=True, padx=5, pady=5)

    canvas = tk.Canvas(main_frame, bd=0, highlightthickness=0)
    canvas.pack(side=tk.LEFT, fill="both", expand=True)

    scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=canvas.yview)
    scrollbar.pack(side=tk.RIGHT, fill="y")

    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

    frame = ttk.Frame(canvas)
    canvas_window_id = canvas.create_window((0, 0), window=frame, anchor="nw")

    def on_frame_configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    frame.bind("<Configure>", on_frame_configure)

    def on_canvas_configure(event):
        canvas.itemconfig(canvas_window_id, width=event.width)
        canvas.configure(scrollregion=canvas.bbox("all"))

    canvas.bind("<Configure>", on_canvas_configure)

    notebook = ttk.Notebook(frame)
    notebook.pack(fill="both", expand=True, padx=5, pady=5)

    build_tab = ttk.Frame(notebook)
    notebook.add(build_tab, text=l("main", SAU_LOCALIZATION))

    build_frame = ttk.Frame(build_tab)
    build_frame.pack(fill="x", padx=8, pady=8)
    build_frame.grid_columnconfigure(0, weight=0)
    build_frame.grid_columnconfigure(1, weight=1)
    build_frame.grid_columnconfigure(2, weight=0)

    default_icon = "icon\\T_icon.ico" if os.path.isfile("icon\\T_icon.ico") else ""

    name_var = tk.StringVar(value="")
    archive_var = tk.StringVar(value="")
    icon_var = tk.StringVar(value=default_icon)
    image_dir_var = tk.StringVar(value="")
    exe_dest_var = tk.StringVar(value="")

    def browse_file(var, filetypes):
        path = filedialog.askopenfilename(parent=SAU_GUI, filetypes=filetypes)
        if path:
            var.set(os.path.normpath(path))

    def browse_dir(var):
        path = filedialog.askdirectory(parent=SAU_GUI)
        if path:
            var.set(os.path.normpath(path))

    def browse_save_exe(var):
        path = filedialog.asksaveasfilename(parent=SAU_GUI, defaultextension=".exe",
                                            filetypes=[(f'EXE {l("file", SAU_LOCALIZATION)}', "*.exe")])
        if path:
            var.set(os.path.normpath(path))

    build_fields = [
        (l("program_name", SAU_LOCALIZATION), name_var, None),
        (f'{l("archive", SAU_LOCALIZATION)} {l("with_code", SAU_LOCALIZATION)}', archive_var,
         lambda v=archive_var: browse_file(v, [(f'ZIP {l("archive", SAU_LOCALIZATION)}', "*.zip")])),
        (f'{l("icon", SAU_LOCALIZATION)} ({l("optional", SAU_LOCALIZATION)})', icon_var,
         lambda v=icon_var: browse_file(v, [(l("icon", SAU_LOCALIZATION), "*.ico")])),
        (f'{l("dir", SAU_LOCALIZATION)} {l("for", SAU_LOCALIZATION)} info_image ({l("optional", SAU_LOCALIZATION)})', image_dir_var,
         lambda v=image_dir_var: browse_dir(v)),
        (f'{l("installation_path", SAU_LOCALIZATION)} EXE', exe_dest_var,
         lambda v=exe_dest_var: browse_save_exe(v)),
    ]

    for row_idx, (text, var, browse_cmd) in enumerate(build_fields):
        ttk.Label(build_frame, text=text).grid(row=row_idx, column=0, padx=3, pady=4, sticky=tk.W)
        ttk.Entry(build_frame, textvariable=var).grid(row=row_idx, column=1, padx=3, pady=4, sticky=tk.EW)
        if browse_cmd:
            ttk.Button(build_frame, text=l("review", SAU_LOCALIZATION), command=browse_cmd).grid(
                row=row_idx, column=2, padx=3, pady=4, sticky=tk.E
            )

    install_buttons = []
    install_status = ttk.Label(build_tab, text=l("ready", SAU_LOCALIZATION))

    def set_install_state(state):
        for btn in install_buttons:
            btn.config(state=state)

    def start_task(task, ok_text):
        set_install_state("disabled")
        install_status.config(text=l("in_progress_wait", SAU_LOCALIZATION))

        def on_done(success, result):
            set_install_state("normal")
            install_status.config(text=l("ready", SAU_LOCALIZATION))
            if success and result is False:
                messagebox.showinfo(RS(), f'Python 3.x {l("already_installed")}', SAU_LOCALIZATION)
            elif success:
                messagebox.showinfo(RS(), ok_text)
            else:
                messagebox.showerror(RS(), f'{l("error")}: {result}', SAU_LOCALIZATION)

        run_in_background(SAU_GUI, task, on_done)

    def unpack_archive_task(archive_path):
        if not archive_path or not os.path.isfile(archive_path):
            raise FileNotFoundError(f'{l("archive", SAU_LOCALIZATION)} {archive_path} {l("not_found", SAU_LOCALIZATION)}')
        with zipfile.ZipFile(archive_path, "r") as zip_ref:
            zip_ref.extractall(os.getcwd(), pwd=ARCHIVE_PASSWORD)
        logger.info(f'SAU - {l("archive", SAU_LOCALIZATION)} {archive_path} {l("success_unpacked", SAU_LOCALIZATION)}')
        return True

    buttons_frame = ttk.Frame(build_tab)
    buttons_frame.pack(fill="x", padx=8, pady=(0, 8))

    btn_python_x32 = ttk.Button(buttons_frame, text=f'{l("install", SAU_LOCALIZATION)} Python x32',
                                command=lambda: start_task(lambda: install_python("x32"), f'Python x32 {l("already_installed", SAU_LOCALIZATION)}'))
    btn_python_x64 = ttk.Button(buttons_frame, text=f'{l("install", SAU_LOCALIZATION)} Python x64',
                                command=lambda: start_task(lambda: install_python("x64"), f'Python x64 {l("already_installed", SAU_LOCALIZATION)}'))
    btn_libraries = ttk.Button(buttons_frame, text=f'{l("install", SAU_LOCALIZATION)} {l("libraries")}',
                               command=lambda: start_task(install_library, f'{l("libraries", SAU_LOCALIZATION)} {l("already_installed", SAU_LOCALIZATION)}'))

    def start_unpack():
        archive = archive_var.get().strip()
        if not archive:
            messagebox.showwarning(RS(), l("specify_archive", SAU_LOCALIZATION))
            return
        start_task(lambda: unpack_archive_task(archive),
                   f'{l("archive", SAU_LOCALIZATION)} {l("success_unpacked", SAU_LOCALIZATION)}')

    btn_unpack = ttk.Button(buttons_frame, text=l("unpack_archive", SAU_LOCALIZATION), command=start_unpack)

    for btn in (btn_python_x32, btn_python_x64, btn_libraries, btn_unpack):
        btn.pack(fill="x", pady=3)
        install_buttons.append(btn)

    install_status.pack(fill="x", padx=3, pady=(4, 0))

    general_tab = ttk.Frame(notebook)
    notebook.add(general_tab, text=l("SAU", SAU_LOCALIZATION))

    general_frame = ttk.Frame(general_tab)
    general_frame.pack(padx=0, pady=0, fill="x")

    general_frame.grid_columnconfigure(0, weight=0)
    general_frame.grid_columnconfigure(1, weight=1)
    general_frame.grid_columnconfigure(2, weight=0)

    widgets = {}

    kpp_tab = ttk.Frame(notebook)
    notebook.add(kpp_tab, text=f'{l("pac", SAU_LOCALIZATION)} - {PROGRAM_AUTHENTICATION_CLYTH}')

    kpp_text = tk.Text(kpp_tab, wrap="word", height=8, padx=8, pady=8)
    kpp_text.insert("1.0", f'{l("pac_text", SAU_LOCALIZATION)}.\n\n{l("pac_text2", SAU_LOCALIZATION)}')
    kpp_text.config(state="disabled")
    kpp_text.pack(fill="both", expand=True, padx=8, pady=8)

    def get_variable_type(var_name, var_value):
        type_mapping = {
            "str_path": ["settings_path", "log_path", "images_path"],
            "int": ["clyth", "ultimate_load_cpu", "ultimate_load_ram", "time_sleep_to_scan",
                    "time_to_update_process_list", "time_to_close_window", "time_sleep_to_close_question",
                    "time_sleep_to_close_question2"],
            "bool": ["message", "alert_sound", "reboot_os", "force_software", "animation_defolt"],
            "str_list": ["bad_process", "exception_process", "black_theme", "dark_theme", "white_theme",
                         "red_theme", "gray_theme", "orange_theme", "lime_theme", "theme"],
        }

        if isinstance(var_value, dict) and "type" in var_value:
            return var_value["type"], var_value.get("name", var_name)

        for var_type, var_list in type_mapping.items():
            if var_name in var_list:
                return var_type, var_name

        return "str", var_name

    settings_built = False

    def build_settings():
        nonlocal settings_built
        if settings_built:
            return
        settings_built = True

        spec = importlib.util.spec_from_file_location("config_runtime", "config.py")
        cfg = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cfg)
        config_values = vars(cfg)
        config_comments = read_config()

        row_counter = 0
        for var_name, var_value in config_values.items():
            if var_name.startswith("__"):
                continue

            if var_name in globals() or var_name in locals():
                continue

            var_type, display_name = get_variable_type(var_name, var_value)

            actual_value = var_value.get("value", var_value) if isinstance(var_value, dict) and "value" in var_value else var_value

            comment_text = config_comments.get(var_name, "")
            if comment_text:
                comment_label = ttk.Label(general_frame, text=comment_text, foreground="gray")
                comment_label.grid(row=row_counter, column=0, columnspan=3, padx=5, pady=(2, 0), sticky=tk.W)
                row_counter += 1

            var, widget, error_label, row_increment_step = create_input_widget(
                general_frame, display_name, var_type, actual_value, row_counter
            )
            widgets[var_name] = {
                "widget": widget,
                "var": var,
                "type": var_type,
                "error_label": error_label,
                "comment": comment_text,
            }
            row_counter += row_increment_step

        frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))
        canvas.yview_moveto(0)

    def delete_item(path):
        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
                logger.info(f'SAU - {l("delete_dir", SAU_LOCALIZATION)}: {path}')
            else:
                os.remove(path)
                logger.info(f'SAU - {l("delete_file", SAU_LOCALIZATION)}: {path}')

            return True
        except Exception as e:
            logger.exception(f'SAU - {l("delete_error", SAU_LOCALIZATION)} {path}')
            messagebox.showerror(RS(), f'{l("delete_error", SAU_LOCALIZATION)} {path}:\n{e}')
            return False

    def apply_settings():
        global PROGRAM_NAME, ARCHIVE_PATH, COMPILING_COMMAND, path_to_copy

        program_name = name_var.get().strip()
        archive_path = archive_var.get().strip()
        icon_path = icon_var.get().strip()
        image_dir = image_dir_var.get().strip()
        exe_dest = exe_dest_var.get().strip()

        if not program_name:
            messagebox.showerror(RS(), l("enter_program_name", SAU_LOCALIZATION))
            return
        if not os.path.isfile(archive_path):
            messagebox.showerror(RS(), f'{l("archive", SAU_LOCALIZATION)} {archive_path} {l("not_found", SAU_LOCALIZATION)}')
            return
        if icon_path and not os.path.isfile(icon_path):
            messagebox.showerror(RS(), f'{l("file_not_found", SAU_LOCALIZATION)}: {icon_path}')
            return

        PROGRAM_NAME = program_name
        ARCHIVE_PATH = archive_path
        COMPILING_COMMAND = build_compiling_command(program_name, icon_path)
        path_to_copy = exe_dest

        settings_data = {}
        config_comments_to_save = {}
        valid = True

        for var_name, widget_data in widgets.items():
            value = widget_data["var"].get()
            var_type = widget_data["type"]
            error_label = widget_data["error_label"]
            error_label.config(text="")
            config_comments_to_save[var_name] = widget_data["comment"]

            is_valid = True
            error_message = ""

            if not value and var_type != "bool":
                is_valid = False
                error_message = l("field_cannot_be_empty", SAU_LOCALIZATION)

            elif var_type == "int":
                is_valid, error_message = validate_int_with_limit(value, 99)
                if is_valid:
                    settings_data[var_name] = int(value)

            elif var_type in ("str_list", "dict"):
                is_valid, error_message = validate_string_list(value)
                if is_valid:
                    try:
                        settings_data[var_name] = ast.literal_eval(value.strip())
                    except Exception as e:
                        is_valid = False
                        error_message = f'{l("parsing_error", SAU_LOCALIZATION)}: {e}'
                        logger.exception(l("parsing_error", SAU_LOCALIZATION))

            elif var_type == "str_path":
                is_valid, error_message = validate_path(value)
                if is_valid:
                    settings_data[var_name] = value

            elif var_type == "bool":
                settings_data[var_name] = value == "True"

            else:
                is_valid, error_message = validate_string(value)
                if is_valid:
                    settings_data[var_name] = value

            if not is_valid:
                error_label.config(text=error_message)
                valid = False

        if not valid:
            messagebox.showerror(RS(), l("fix_problem_in_fields", SAU_LOCALIZATION))
            return

        if not messagebox.askyesno(RS(), l("recompilation_required_continue", SAU_LOCALIZATION)):
            return

        set_ui_state("disabled")

        def run_compilation():
            try:
                SAU_GUI.after(0, lambda: [compilation_label.config(text=l("create_backup", SAU_LOCALIZATION)), progress_bar.config(value=10)])
                if config_exists():
                    SAU_GUI.after(0, lambda: [compilation_label.config(text=l("create_backup", SAU_LOCALIZATION)), progress_bar.config(value=10)])
                    if not backup_settings():
                        raise Exception(l("create_backup_error", SAU_LOCALIZATION))

                SAU_GUI.after(0, lambda: [compilation_label.config(text=l("save_settings", SAU_LOCALIZATION)), progress_bar.config(value=25)])
                if not save_settings(settings_data, config_comments_to_save):
                    raise Exception(l("save_settings_error", SAU_LOCALIZATION))

                SAU_GUI.after(0, lambda: [compilation_label.config(text=l("unpacking_source_code", SAU_LOCALIZATION)), progress_bar.config(value=40)])
                if not extract_archive(ARCHIVE_PATH):
                    raise Exception(l("unpacking_source_code_error", SAU_LOCALIZATION))

                SAU_GUI.after(0, lambda: [compilation_label.config(text=l("preparing_files", SAU_LOCALIZATION)), progress_bar.config(value=50)])
                if os.path.exists("T.py"):
                    if os.path.exists(f"{PROGRAM_NAME}.py"):
                        os.remove(f"{PROGRAM_NAME}.py")
                    os.rename("T.py", f"{PROGRAM_NAME}.py")
                    logger.info(f'SAU - {l("file", SAU_LOCALIZATION)} {l("success", SAU_LOCALIZATION)} {l("renamed", SAU_LOCALIZATION)} {PROGRAM_NAME}.py')
                else:
                    if not os.path.exists(f"{PROGRAM_NAME}.py"):
                        raise Exception(f'{l("file")} T.py {l("not_found", SAU_LOCALIZATION)} {l("in", SAU_LOCALIZATION)} {l("archive", SAU_LOCALIZATION)}!')

                SAU_GUI.after(0, lambda: [compilation_label.config(text=f'{l("compilation", SAU_LOCALIZATION)} {l("in", SAU_LOCALIZATION)} EXE...'), progress_bar.config(value=60)])
                if not compiling_crowbar():
                    raise Exception(f'{l("error", SAU_LOCALIZATION)} {l("during_recompilation", SAU_LOCALIZATION)}')

                SAU_GUI.after(0, lambda: [compilation_label.config(text=l("copying_files", SAU_LOCALIZATION)), progress_bar.config(value=90)])

                def finalize():
                    if copy_files(image_dir, exe_dest):
                        create_lnk(exe_dest, RS())
                        progress_bar.config(value=100)
                        compilation_label.config(text=l("adding_to_autorun", SAU_LOCALIZATION))
                        if messagebox.askyesno(RS(), l("add_program_to_autorun", SAU_LOCALIZATION)):
                            add_to_autorun(exe_dest)
                        comment = f'{l("success", SAU_LOCALIZATION)} {l("completed", SAU_LOCALIZATION)}'
                        compilation_label.config(text=comment)
                        messagebox.showinfo(RS(), comment)
                    set_ui_state("normal")

                SAU_GUI.after(0, finalize)

            except Exception as e:
                messagebox.showerror(RS(), f'{l("error", SAU_LOCALIZATION)} {l("during_recompilation", SAU_LOCALIZATION)}:\n{e}')
                compilation_label.config(text=f'{l("error", SAU_LOCALIZATION)} {l("during_recompilation", SAU_LOCALIZATION)}')
                progress_bar.config(value=0)
                set_ui_state("normal")

        threading.Thread(target=run_compilation, daemon=True).start()

    def delete_cache():
        if not messagebox.askyesno(RS(), l("delete_compiling_cache", SAU_LOCALIZATION)):
            return

        global config_log_path
        protected_names = [f"{PROGRAM_NAME}.exe", "config.py", config_log_path]
        protected_extensions = (".txt", ".log", ".exe")

        current_dir = os.getcwd()
        deleted_count = 0

        try:
            for item in os.listdir(current_dir):
                if item.endswith(protected_extensions) or item in protected_names:
                    continue

                should_delete = False

                if item in ["dist", "build"] and os.path.isdir(item):
                    should_delete = True
                elif item.endswith(".py"):
                    should_delete = True
                elif item.endswith((".bin", ".pyd")):
                    should_delete = True

                if should_delete:
                    if delete_item(item):
                        deleted_count += 1

            comment = f'{l("clean_completed_deleted_objects", SAU_LOCALIZATION)}: {deleted_count}'
            logger.info(f"SAU - {comment}")
            messagebox.showinfo(RS(), comment)
        except Exception:
            logger.exception(f'SAU - {l("clean_cache_error", SAU_LOCALIZATION)}')
            messagebox.showerror(RS(), l("clean_cache_error", SAU_LOCALIZATION))

    status_frame = ttk.Frame(general_tab)
    status_frame.pack(fill="x", side=tk.BOTTOM, pady=5)

    compilation_label = ttk.Label(status_frame, text=l("ready", SAU_LOCALIZATION))
    compilation_label.pack(side=tk.TOP, anchor="w", padx=5)

    progress_bar = ttk.Progressbar(status_frame, orient="horizontal", mode="determinate")
    progress_bar.pack(fill="x", padx=5, pady=2)
    progress_bar["value"] = 0

    action_buttons = []

    def set_ui_state(state="normal"):
        for btn in action_buttons:
            btn.config(state=state)

    def open_current_dir():
        try:
            os.startfile(os.getcwd())
        except Exception:
            logger.exception(f'{l("open_error", SAU_LOCALIZATION)} {l("dir", SAU_LOCALIZATION)}')

    def open_log_file():
        try:
            if os.path.exists(config_log_path):
                os.startfile(config_log_path)
            else:
                messagebox.showwarning(RS(), f'{l("not_found", SAU_LOCALIZATION)} {l("log", SAU_LOCALIZATION)}')
        except Exception:
            logger.exception(f'{l("open_error", SAU_LOCALIZATION)} {l("log", SAU_LOCALIZATION)}')

    button_frame = ttk.Frame(general_tab)
    button_frame.pack(pady=5)

    export_button = ttk.Button(button_frame, text=l("export", SAU_LOCALIZATION), command=lambda: backup_settings(export=True))
    export_button.grid(row=0, column=0, padx=3, pady=2)

    import_button = ttk.Button(button_frame, text=l("import", SAU_LOCALIZATION), command=lambda: read_config(True))
    import_button.grid(row=0, column=1, padx=3, pady=2)

    delete_cache_button = ttk.Button(button_frame, text=l("delete_cache", SAU_LOCALIZATION), command=delete_cache)
    delete_cache_button.grid(row=0, column=2, padx=3, pady=2)

    apply_button = ttk.Button(button_frame, text=l("apply", SAU_LOCALIZATION), command=apply_settings)
    apply_button.grid(row=0, column=3, padx=3, pady=2)

    open_dir_button = ttk.Button(button_frame, text=f'{l("open", SAU_LOCALIZATION)} {l("dir", SAU_LOCALIZATION)}', command=open_current_dir)
    open_dir_button.grid(row=1, column=0, columnspan=2, padx=3, pady=2, sticky="ew")

    open_log_button = ttk.Button(button_frame, text=f'{l("open", SAU_LOCALIZATION)} {l("log", SAU_LOCALIZATION)}', command=open_log_file)
    open_log_button.grid(row=1, column=2, columnspan=2, padx=3, pady=2, sticky="ew")

    action_buttons.extend([
        export_button, import_button, delete_cache_button,
        apply_button, open_dir_button, open_log_button
    ])

    frame.update_idletasks()
    canvas.config(scrollregion=canvas.bbox("all"))

    def on_tab_changed(event):
        current = notebook.select()
        if current == str(general_tab):
            if not os.path.isfile("config.py"):
                messagebox.showwarning(RS(), l("config_not_found", SAU_LOCALIZATION))
                notebook.select(build_tab)
                return
            build_settings()

    notebook.bind("<<NotebookTabChanged>>", on_tab_changed)

    def ask_archive_on_start():
        if archive_var.get().strip() and os.path.isfile(archive_var.get().strip()):
            return
        path = filedialog.askopenfilename(parent=SAU_GUI,
                                          filetypes=[(f'ZIP {l("archive", SAU_LOCALIZATION)}', "*.zip")])
        if path:
            archive_var.set(os.path.normpath(path))
            start_unpack()

    SAU_GUI.after(200, ask_archive_on_start)

    SAU_GUI.mainloop()



def SAU(current_theme):
    global ARCHIVE_PASSWORD
    ARCHIVE_PASSWORD = b"0000"

    def select_language():
        result = {"lang": "ru"}
        SL = tk.Tk()
        SL.title(RS())
        apply_global_theme(SL, current_theme)

        ttk.Label(SL, text="Select language:").pack(padx=15, pady=(12, 6))
        lang_var = tk.StringVar(value="ru")
        for lang in ["(ru) Русский", "(ua) Українська", "(en) English"]:
            ttk.Radiobutton(SL, text=lang, variable=lang_var, value=lang[1:3]).pack(anchor=tk.W, padx=20)

        def confirm():
            result["lang"] = lang_var.get()
            SL.destroy()

        ttk.Button(SL, text="OK", command=confirm).pack(pady=12)
        SL.protocol("WM_DELETE_WINDOW", confirm)
        SL.mainloop()
        return result["lang"]

    global CURRENT_LOCALIZATION, SAU_LOCALIZATION
    SAU_LOCALIZATION = select_language()
    CURRENT_LOCALIZATION = SAU_LOCALIZATION

    try:
        crowbar_settings(current_theme)
    except:
        logger.exception(l("sau_critical_error", SAU_LOCALIZATION))



if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    from elevate import elevate
    elevate()
    config_log_path = simpledialog.askstring(title=RS(), prompt=l("enter_log_name", SAU_LOCALIZATION))
    if config_log_path:
        logger.add(config_log_path, format="{time} {level} {message}", rotation="10 MB", compression="zip")
    current_theme = THEME[DEFAULT_THEME]
    SAU(current_theme)
else:
    from config import LOG_PATH
    config_log_path = LOG_PATH