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
from tkinter import ttk, messagebox
import tkinter as tk
# Логирование
from loguru import logger
# Потоки для поиска
import threading
import queue
# Работа с реестром
import winreg

from OF import apply_global_theme, pac, create_menubar
from languages import l
from RS import RS
from config import THEME, DEFAULT_USER_NAME

REGISTRY_EDITOR_VERSION = "0.4.11 Beta"

ROOT_KEYS = {
    "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
    "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
    "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
    "HKEY_USERS": winreg.HKEY_USERS,
    "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG,
}
REG_TYPE_NAMES = {
    winreg.REG_SZ: "REG_SZ",
    winreg.REG_EXPAND_SZ: "REG_EXPAND_SZ",
    winreg.REG_BINARY: "REG_BINARY",
    winreg.REG_DWORD: "REG_DWORD",
    winreg.REG_DWORD_BIG_ENDIAN: "REG_DWORD_BIG_ENDIAN",
    winreg.REG_QWORD: "REG_QWORD",
    winreg.REG_MULTI_SZ: "REG_MULTI_SZ",
    winreg.REG_NONE: "REG_NONE",
    winreg.REG_LINK: "REG_LINK",
}
DEFAULT_VALUE_NAME = "(По умолчанию)"
PLACEHOLDER_TEXT = "Загрузка…"
ROW_BATCH_SIZE = 200
PROGRESS_EVERY = 100
EDITABLE_TYPES = [
    ("REG_SZ", winreg.REG_SZ),
    ("REG_EXPAND_SZ", winreg.REG_EXPAND_SZ),
    ("REG_MULTI_SZ", winreg.REG_MULTI_SZ),
    ("REG_DWORD", winreg.REG_DWORD),
    ("REG_DWORD_BIG_ENDIAN", winreg.REG_DWORD_BIG_ENDIAN),
    ("REG_QWORD", winreg.REG_QWORD),
    ("REG_BINARY", winreg.REG_BINARY),
]

def split_path(path):
    path = path.strip().replace("/", "\\").strip("\\")
    if not path:
        raise ValueError(l("enter_regedit_path"))

    root_name, separator, subkey = path.partition("\\")
    root_name = root_name.upper()
    if root_name not in ROOT_KEYS:
        raise ValueError(f'{l("not_found_bush")}: {root_name}')

    return root_name, subkey if separator else ""



def open_key(root_name, subkey):
    # Только чтение: KEY_READ, без прав на запись.
    return winreg.OpenKey(ROOT_KEYS[root_name], subkey, 0, winreg.KEY_READ)



def open_key_write(root_name, subkey):
    return winreg.OpenKey(ROOT_KEYS[root_name], subkey, 0,
                          winreg.KEY_READ | winreg.KEY_SET_VALUE)



def enum_subkeys(key):
    names = []
    index = 0
    while True:
        try:
            names.append(winreg.EnumKey(key, index))
        except OSError:
            break
        index += 1
    return names



def enum_values(key):
    values = []
    index = 0
    while True:
        try:
            values.append(winreg.EnumValue(key, index))
        except OSError:
            break
        index += 1
    return values



def type_name(value_type):
    return REG_TYPE_NAMES.get(value_type, f"Тип {value_type}")



def display_name(name):
    return name or DEFAULT_VALUE_NAME



def format_data(value, value_type):
    """Преобразует значение реестра в текст для поля ввода (обратно к parse_data)."""
    if value is None:
        return ""
    if value_type in (winreg.REG_SZ, winreg.REG_EXPAND_SZ):
        return str(value)
    if value_type == winreg.REG_MULTI_SZ:
        return "|".join(str(item) for item in value)
    if value_type in (winreg.REG_DWORD, winreg.REG_QWORD):
        return str(int(value))
    if value_type == winreg.REG_BINARY:
        return " ".join(f"{b:02X}" for b in bytes(value))
    return str(value)



def _parse_int(text, maximum):
    try:
        number = int(text.strip(), 0)
    except ValueError:
        raise ValueError(l("enter_an_integer")) from None
    if not 0 <= number <= maximum:
        raise ValueError(f'{l("a_big_integer")} {maximum}.')
    return number



def parse_data(text, value_type):
    if value_type in (winreg.REG_SZ, winreg.REG_EXPAND_SZ):
        return text
    if value_type == winreg.REG_MULTI_SZ:
        return [part.strip() for part in text.split("|")] if text.strip() else []
    if value_type in (winreg.REG_DWORD, winreg.REG_DWORD_BIG_ENDIAN):
        return _parse_int(text, 0xFFFFFFFF)
    if value_type == winreg.REG_QWORD:
        return _parse_int(text, 0xFFFFFFFFFFFFFFFF)
    return bytes.fromhex(text) # REG_BINARY и прочие типы



def ask_value(master, name="", value_type=winreg.REG_SZ, data_text="",
              new=False, value=None):
    result = {}

    if value is not None and not data_text:
        data_text = format_data(value, value_type)

    win = tk.Toplevel(master)
    win.title(RS())
    win.transient(master)
    win.resizable(False, False)

    frame = tk.Frame(win, padx=10, pady=10)
    frame.pack(fill="both", expand=True)
    frame.columnconfigure(1, weight=1)

    name_var = tk.StringVar(value=name)
    type_var = tk.StringVar(value=type_name(value_type))
    data_var = tk.StringVar(value=data_text)

    tk.Label(frame, text=f'{l("name")}:').grid(row=0, column=0, sticky="w", pady=3)
    name_entry = tk.Entry(frame, textvariable=name_var, width=50,
                          state="normal" if new else "readonly")
    name_entry.grid(row=0, column=1, sticky="ew", pady=3)

    tk.Label(frame, text=f'{l("type")}:').grid(row=1, column=0, sticky="w", pady=3)
    type_box = tk.OptionMenu(frame, type_var, *[label for label, _ in EDITABLE_TYPES])
    type_box.config(width=20, state="normal" if new else "disabled")
    type_box.grid(row=1, column=1, sticky="w", pady=3)

    tk.Label(frame, text=f'{l("meaning")}:').grid(row=2, column=0, sticky="w", pady=3)
    data_entry = tk.Entry(frame, textvariable=data_var, width=50)
    data_entry.grid(row=2, column=1, sticky="ew", pady=3)
    data_entry.focus_set()
    data_entry.icursor("end")

    tk.Label(frame, text=f'{l("separate_string")} "|". {l("binary_data")}',
             fg="gray").grid(row=3, column=1, sticky="w")

    def ok(_event=None):
        try:
            final_type = dict(EDITABLE_TYPES)[type_var.get()] if new else value_type
            data = parse_data(data_var.get(), final_type)
        except Exception as e:
            messagebox.showerror(RS(), e, parent=win)
            return
        result.update(name=name_var.get().strip() if new else name,
                      type=final_type, data=data)
        win.destroy()

    def cancel(_event=None):
        win.destroy()

    buttons = tk.Frame(frame)
    buttons.grid(row=4, column=0, columnspan=2, sticky="e", pady=(10, 0))
    tk.Button(buttons, text=l("ok"), command=ok, width=10).pack(side="left", padx=(0, 6))
    tk.Button(buttons, text=l("cancel"), command=cancel, width=10).pack(side="left")

    win.bind("<Return>", ok)
    win.bind("<Escape>", cancel)
    win.protocol("WM_DELETE_WINDOW", cancel)

    (name_entry if new else data_entry).focus_set()
    win.wait_visibility()
    win.grab_set()
    win.wait_window()
    return result or None



class RegistrySearch(threading.Thread):
    """Фоновый поиск по реестру"""
    def __init__(self, roots, query, out_queue, cancel_event):
        super().__init__(daemon=True)
        self.roots = roots
        self.query = query
        self.out_queue = out_queue
        self.cancel_event = cancel_event

    def run(self):
        visited = 0
        found = 0
        batch = []
        stack = list(reversed(self.roots))

        try:
            while stack and not self.cancel_event.is_set():
                root_name, subkey = stack.pop()
                visited += 1
                full_path = root_name + ("\\" + subkey if subkey else "")
                children = []

                try:
                    with open_key(root_name, subkey) as key:
                        for name, data, value_type in enum_values(key):
                            rendered = format_data(data)
                            if self.query in name.casefold() or self.query in rendered.casefold():
                                batch.append((
                                    f"{full_path} :: {display_name(name)}",
                                    type_name(value_type),
                                    rendered,
                                ))
                                found += 1
                        children = enum_subkeys(key)
                except OSError as e:
                    if DEBUG_MODE:
                        logger.debug(f'RE - {l("skip_unavalivable_section")} {full_path}, {e}')

                for child in reversed(children):
                    stack.append((root_name, f"{subkey}\\{child}" if subkey else child))

                if len(batch) >= ROW_BATCH_SIZE:
                    self.out_queue.put(("rows", batch))
                    batch = []

                if visited % PROGRESS_EVERY == 0:
                    self.out_queue.put(("progress", visited, found))

        except:
            logger.exception(f'RE - l("search_error")')
            self.out_queue.put(("error", str(exc)))

        finally:
            if batch:
                self.out_queue.put(("rows", batch))
            self.out_queue.put(("done", visited, found, self.cancel_event.is_set()))



class RegistryEditor:
    """Редактор реестра"""
    POLL_MS = 50

    def __init__(self, RE_GUI):
        self.RE_GUI = RE_GUI
        self.RE_GUI.title(RS())
        self.RE_GUI.geometry("900x600")

        self.path_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Готово")

        self.search_queue = None
        self.cancel_event = None
        self.search_thread = None

        self.current_path = ""
        self._targets = {} # iid строки таблицы -> (путь раздела, имя значения)

        self._build_ui()
        self._populate_roots()
        self.RE_GUI.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        toolbar = tk.Frame(self.RE_GUI, padx=6, pady=6)
        toolbar.pack(fill="x")

        tk.Label(toolbar, text="Раздел:").pack(side="left")
        path_entry = tk.Entry(toolbar, textvariable=self.path_var)
        path_entry.pack(side="left", fill="x", expand=True, padx=6)
        path_entry.bind("<Return>", lambda _e: self.open_path())
        tk.Button(toolbar, text="Открыть", command=self.open_path).pack(side="left")

        searchbar = tk.Frame(self.RE_GUI, padx=6, pady=0)
        searchbar.pack(fill="x", pady=(0, 6))

        tk.Label(searchbar, text="Поиск:").pack(side="left")
        search_entry = tk.Entry(searchbar, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=6)
        search_entry.bind("<Return>", lambda _e: self.start_search())

        self.search_button = tk.Button(
            searchbar, text="Искать (пустой раздел = все)", command=self.start_search
        )
        self.search_button.pack(side="left")

        self.stop_button = tk.Button(searchbar, text="Стоп", command=self.stop_search,
                                    state="disabled")
        self.stop_button.pack(side="left", padx=(6, 0))

        panes = tk.PanedWindow(self.RE_GUI, orient="horizontal", sashwidth=5)
        panes.pack(fill="both", expand=True, padx=6, pady=4)

        left = tk.Frame(panes)
        right = tk.Frame(panes)
        panes.add(left, stretch="always")
        panes.add(right, stretch="always")

        self.tree = ttk.Treeview(left, show="tree")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewOpen>>", self._on_tree_open)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        columns = ("name", "type", "data")
        self.values = ttk.Treeview(right, columns=columns, show="headings")
        self.values.heading("name", text="Имя")
        self.values.heading("type", text="Тип")
        self.values.heading("data", text="Данные")
        self.values.column("name", width=420, anchor="w")
        self.values.column("type", width=130, anchor="w")
        self.values.column("data", width=500, anchor="w")

        vsb = tk.Scrollbar(right, orient="vertical", command=self.values.yview)
        self.values.configure(yscrollcommand=vsb.set)
        self.values.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        self.values.bind("<Double-1>", self._edit_selected)
        self.values.bind("<Button-3>", self._on_values_right_click)
        self._build_context_menu()

        status = tk.Label(self.RE_GUI, textvariable=self.status_var, anchor="w",
                        padx=5, pady=5, bd=1, relief="sunken")
        status.pack(fill="x")

    def _populate_roots(self):
        for name in ROOT_KEYS:
            node = self.tree.insert("", "end", text=name, values=(name, ""))
            self._add_placeholder(node)

    def _add_placeholder(self, node):
        self.tree.insert(node, "end", text=PLACEHOLDER_TEXT, values=("__placeholder__", ""))



    def _node_path(self, node):
        parts = []
        current = node
        while current:
            text = self.tree.item(current, "text")
            if text:
                parts.append(text)
            current = self.tree.parent(current)
        return "\\".join(reversed(parts))

    def _on_tree_open(self, _event):
        node = self.tree.focus()
        children = self.tree.get_children(node)
        if len(children) == 1 and self.tree.item(children[0], "text") == PLACEHOLDER_TEXT:
            self.tree.delete(children[0])
            self._load_subkeys(node)

    def _load_subkeys(self, node):
        path = self._node_path(node)
        try:
            root_name, subkey = split_path(path)
            with open_key(root_name, subkey) as key:
                names = enum_subkeys(key)
        except:
            logger.exception(f'RE - {l("read_error")} - {path}')
            self._add_placeholder(node) # чтобы можно было повторить попытку
            self.status_var.set(l("permission_error"))
            return

        for name in sorted(names, key=str.casefold):
            child = self.tree.insert(node, "end", text=name, values=(name, ""))
            self._add_placeholder(child)

        self.status_var.set(f'{l("subsections")}: {len(names)}')

    def _on_tree_select(self, _event):
        selection = self.tree.selection()
        if not selection:
            return
        path = self._node_path(selection[0])
        self.path_var.set(path)
        self._show_values(path)



    def open_path(self):
        path = self.path_var.get().strip()
        try:
            root_name, subkey = split_path(path)
            with open_key(root_name, subkey):
                pass
        except:
            comment = f'{l("read_error")} - {path}'
            messagebox.showerror(RS(), comment)
            logger.exception(f'RE - {comment}')
            return

        self._show_values(path)
        #self.status_var.set(f"Открыт раздел: {path}")

    def _show_values(self, path):
        self.values.delete(*self.values.get_children())
        self._targets.clear()
        try:
            root_name, subkey = split_path(path)
            with open_key(root_name, subkey) as key:
                entries = enum_values(key)
        except:
            comment = f'{l("read_error")} - {path}'
            self.status_var.set(comment)
            logger.exception(f'RE - {comment}')
            return

        self.current_path = path
        for name, data, value_type in entries:
            iid = self.values.insert(
                "", "end",
                values=(display_name(name), type_name(value_type), format_data(data)),
            )
            self._targets[iid] = (path, name)
        self.status_var.set(f'{l("values")}: {len(entries)} — {path}')



    def _edit_selected(self, _event=None):
        selection = self.values.selection()
        target = self._targets.get(selection[0]) if selection else None
        if not target:
            return
        path, name = target
        try:
            root_name, subkey = split_path(path)
            with open_key(root_name, subkey) as key:
                data, value_type = winreg.QueryValueEx(key, name)
        except:
            comment = f'{l("read_error")} - {path}'
            messagebox.showerror(RS(), comment, parent=self.RE_GUI)
            return

        result = ask_value(self.RE_GUI, name=name,
                           value_type=value_type,
                           data_text=format_data(data, value_type))
        if result and self._write_value(path, name, result["type"], result["data"]):
            self._refresh_after_write(path)

    def _create_value(self, value_type):
        if not self.current_path:
            messagebox.showinfo(RS(), l("open_section"), parent=self.RE_GUI)
            return
        result = ask_value(self.RE_GUI, value_type=value_type, new=True)
        if not result:
            return

        path = self.current_path
        if self._value_exists(path, result["name"]):
            if not messagebox.askyesno(
                RS(),
                f'{l("parameter")} "{display_name(result["name"])}" {l("overwrite?")}',
                parent=self.RE_GUI,
            ):
                return
        if self._write_value(path, result["name"], result["type"], result["data"]):
            self._refresh_after_write(path)

    def _value_exists(self, path, name):
        try:
            root_name, subkey = split_path(path)
            with open_key(root_name, subkey) as key:
                winreg.QueryValueEx(key, name)
            return True
        except:
            logger.exception(f'RE - {l("error")}')
            return False

    def _write_value(self, path, name, value_type, data):
        try:
            root_name, subkey = split_path(path)
            with open_key_write(root_name, subkey) as key:
                winreg.SetValueEx(key, name, 0, value_type, data)
        except:
            comment = f'{l("write_error")} - {path}, {name}'
            logger.exception(f"RE - {comment}")
            messagebox.showerror(RS(), comment, parent=self.RE_GUI)
            return False
        #self.status_var.set(f"Сохранено: {path} :: {display_name(name)}")
        return True

    def _refresh_after_write(self, path):
        if path == self.current_path:
            self._show_values(path)

    def _build_context_menu(self):
        create_menu = tk.Menu(self.RE_GUI, tearoff=0)
        for label, value_type in EDITABLE_TYPES:
            create_menu.add_command(label=label,
                                    command=lambda t=value_type: self._create_value(t))

        self.values_menu = tk.Menu(self.RE_GUI, tearoff=0)
        self.values_menu.add_command(label=l("change"), command=self._edit_selected)
        self.values_menu.add_separator()
        self.values_menu.add_cascade(label=l("create"), menu=create_menu)

    def _on_values_right_click(self, event):
        row = self.values.identify_row(event.y)
        if row:
            self.values.selection_set(row)
        self.values_menu.entryconfig(0, state="normal" if row else "disabled")
        try:
            self.values_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.values_menu.grab_release()



    def start_search(self):
        if self.search_thread and self.search_thread.is_alive():
            return

        query = self.search_var.get().strip().casefold()
        if not query:
            messagebox.showinfo(RS(), l("enter_text_for_search"))
            return

        path = self.path_var.get().strip()
        try:
            if path:
                roots = [split_path(path)]
            else:
                roots = [(name, "") for name in ROOT_KEYS]
        except Exception as e:
            logger.exception(f'RE - {l("error")}')
            messagebox.showerror(RS(), e)
            return

        self.values.delete(*self.values.get_children())
        self._targets.clear()

        self.search_queue = queue.Queue() # новая очередь на каждый поиск
        self.cancel_event = threading.Event()
        self.search_thread = RegistrySearch(roots, query, self.search_queue, self.cancel_event)
        self.search_thread.start()

        self._set_searching(True)
        self.status_var.set(f'{l("search")}...')
        self.RE_GUI.after(self.POLL_MS, self._poll_search)

    def stop_search(self):
        if self.cancel_event:
            self.cancel_event.set()
            self.status_var.set(f'{l("cancel_search")}...')

    def _poll_search(self):
        finished = False
        try:
            while True:
                message = self.search_queue.get_nowait()
                kind = message[0]

                if kind == "rows":
                    for full_text, type_text, rendered in message[1]:
                        full_path, shown = full_text.rsplit(" :: ", 1)
                        raw_name = "" if shown == DEFAULT_VALUE_NAME else shown
                        iid = self.values.insert("", "end", values=(full_text, type_text, rendered))
                        self._targets[iid] = (full_path, raw_name)
                elif kind == "progress":
                    _, visited, found = message
                    self.status_var.set(f'{l("search")}... {l("subsections")}: {visited}; {l("found")}: {found}')

                elif kind == "error":
                    self.status_var.set(f'{l("error")}: {message[1]}')

                elif kind == "done":
                    _, visited, found, cancelled = message
                    #title = "Поиск остановлен" if cancelled else "Поиск завершён"
                    #self.status_var.set(
                    #    f"{title}. Найдено значений: {found}; проверено разделов: {visited}"
                    #)
                    finished = True
        except queue.Empty:
            pass

        if finished:
            self._set_searching(False)
        else:
            self.RE_GUI.after(self.POLL_MS, self._poll_search)

    def _set_searching(self, running):
        self.search_button.config(state="disabled" if running else "normal")
        self.stop_button.config(state="normal" if running else "disabled")

    def _on_close(self):
        if self.cancel_event:
            self.cancel_event.set()
        self.RE_GUI.destroy()



def RE(RUN_IN_RECOVERY=False, current_theme=None, DEBUG_MODE=False):
    if current_theme is None:
        from config import THEME, DEFAULT_THEME
        current_theme = THEME[DEFAULT_THEME]

    RE_GUI = tk.Tk()
    apply_global_theme(RE_GUI, current_theme)

    if RUN_IN_RECOVERY:
        messagebox.showwarning(RS(), l("RE_warning"))

    RegistryEditor(RE_GUI)
    RE_GUI.title(RS())
    create_menubar(RE_GUI, RUN_IN_RECOVERY, DEBUG_MODE=DEBUG_MODE)
    RE_GUI.mainloop()



if __name__ == "__main__":
    from config import DEFAULT_THEME
    theme = THEME[DEFAULT_THEME]
    RE(False, theme)