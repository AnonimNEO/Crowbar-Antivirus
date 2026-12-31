# f'{l("current_language")}'
# Текущий язык (доступные языки: ru, en, ua)
CURRENT_LOCALIZATION = "ru"

# f'{l("total_code_line")}'
# Общее количество строчек кода
ALL_LINE = "~15000"

# f'{l("dir")} {l("for")} {l("logs")}'
# Каталог для логов
LOG_PATH = "log"

# f'{l("encrypt_logs")}'
# Шифровать логи?
ENCRYPT_LOGS = False

# f'{l("dir")} {l("for")} {l("images")}'
# Каталог для изображений
IMAGES_PATH = "."

# f'{l("")}'
# Имя лог файла очистки temp
CLEAR_TEMP_LOG = "Clear_Temp_log"

# f'{l("main_log_file")}'
# Главный лог файл
T_LOG_TXT = "Crawbar_log.txt"

# f'{l("encryption_key")}'
# Ключ Шифрования
CLYTH = "04219421412"

# f'{l("pac")} ({l("pac_transcript")})'
# (КПП) Ключ подлинности программы
PROGRAM_AUTHENTICATION_CLYTH = "88005553535"

# f'{l("interface_settings2")}\n{l("interface_settings")}'
# icon - только иконка, only-windows - только окно, window - иконка и окно
START_INTERFACE = "icon"

# f'{l("can_skip")} {l("contrast")} {l("theme")}'
# Контрастная тема
BLACK_THEME = {"bg": "black", "fg": "white", "bbg": "darkblue", "bfg": "white", "abg": "blue", "afg": "white", "lbg":  "black", "lfg": "white", "stb": "#090909", "tbg": "darkblue", "tfg": "white"}

# f'{l("can_skip")} {l("dark")} {l("theme")}'
# Тёмная тема
DARK_THEME = {"bg": "#1e1f22", "fg": "white", "bbg": "#243048", "bfg": "white", "abg": "#548af7", "afg": "white", "lbg":  "#1e1f22", "lfg": "white", "stb": "#1e1f22", "tbg": "#243048", "tfg": "white"}

# f'{l("can_skip")} {l("white")} {l("theme")}'
# Светлая тема
WHITE_THEME = {"bg": "white", "fg": "black", "bbg": "white", "bfg": "black", "abg": "gray", "afg": "black", "lbg":  "white", "lfg": "black", "stb": "gray", "tbg": "white", "tfg": "black"}

# f'{l("can_skip")} {l("red")} {l("theme")}'
# Красная тема
RED_THEME = {"bg": "black", "fg": "white", "bbg": "darkred", "bfg": "white", "abg": "red", "afg": "black", "lbg":  "black", "lfg": "white", "stb": "red", "tbg": "darkred", "tfg": "white"}

# f'{l("can_skip")} {l("gray")} {l("theme")}'
# Серая тема
GRAY_THEME =  {"bg": "gray", "fg": "white", "bbg": "gray", "bfg": "white", "abg": "white", "afg": "black", "lbg":  "gray", "lfg": "white", "stb": "gray", "tbg": "black", "tfg": "white"}

# f'{l("can_skip")} {l("orange")} {l("theme")}'
# Оранжевая тема
ORANGE_THEME =  {"bg": "gray", "fg": "white", "bbg": "darkorange", "bfg": "white", "abg": "orange", "afg": "black", "lbg":  "gray", "lfg": "darkorange", "stb": "gray", "tbg": "darkorange", "tfg": "black"}

# f'{l("can_skip")} {l("green")} {l("theme")}'
# Зелёная тема
LIME_THEME =  {"bg": "green", "fg": "white", "bbg": "green", "bfg": "white", "abg": "lime", "afg": "black", "lbg":  "green", "lfg": "lime", "stb": "green", "tbg": "lime", "tfg": "black"}

# f'{l("dont_edit")} {l("theme_tuple")}'
# (НЕ РЕДАКТИРОВАТЬ) Кортеж тем
THEME = {"black": BLACK_THEME, "dark": DARK_THEME, "white": WHITE_THEME, "red": RED_THEME, "gray": GRAY_THEME, "orange": ORANGE_THEME, "lime": LIME_THEME}

# f'{l("theme")} {l("default")}'
# Тема по умолчанию
DEFAULT_THEME = "dark"

# f'{l("autorun")} {l("RLP")}'
# Автозапуск Защиты нагрузки
START_LP = False

# f'{l("start_cash")}'
# Старт движка скриптов
START_CASH = True

# f'{l("restart_metod")}'
# Способ перезагрузки ОС (win32com, os, subprocess, bat)
RESTART_WINDOWS = "win32com"

# f'{l("second_to_restart_os")}'
# Через сколько секунд выполнить перезагрузку
TIME_TO_RESTART = "1"

# f'{l("restart?")}'
# Для win32com, True - перезапуск | False - выключение
REBOOT_OS = True

# f'{l("force_off")}'
# Для win32com, закрыть ПО принудительно? True - да (рекомендовано) | False - нет
FORCE_SOFTWARE = True

# f'{l("default_user_name")}'
# Имя пользователя по умолчанию
DEFAULT_USER_NAME = "Admin"

# f'{l("second_to_update_process_list")}'
# Сколько секунд для обновления списка процессов
TIME_TO_UPDATE_PROCESS_LIST = 5