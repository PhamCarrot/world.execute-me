from __future__ import annotations

GREEN, DIM_GREEN = "#4af626", "#1f6b12"
RED = "#ff3b3b"
WHITE, GRAY, DIM = "#e8e8e8", "#8a8f98", "#4a4f58"
YELLOW, AMBER = "#ffd23f", "#ffb000"
CYAN, TEAL = "#3fe0ff", "#00d1b2"
MAGENTA, PURPLE, PEACH = "#ff4fd8", "#a77bff", "#ffb38a"

LOVE = "[bold red]love[/]"

ME_COLOR, YOU_COLOR = PURPLE, PEACH
ME, YOU = f"[{ME_COLOR}]me[/]", f"[{YOU_COLOR}]you[/]"

USER, USER_ID, UID = "LC_User1010", "LC1010", 1010
HOST = "thecity"
LOGIN = f"{USER}@{HOST}"

PROFILE = [
    f"Welcome User ID: {USER_ID}",
    "--------------------------",
    "OS: The City",
    "Host: WSL2 · Linux Subsystem (virtual)",
    "Kernel: [Redacted]",
    "Packages: 2,7182818284",
    "Terminal: Windows Terminal (LobotomyCorp_V2.012)",
    "CPU : [Redacted]",
    "GPU : [Redacted]",
    f"User: {USER}",
    f"User ID: {USER_ID}",
]

STACK = ["world", "python3.11", "linux-wsl2", "hyper-v", HOST]

PROCESSES = [
    (1, "root", "/sbin/init", "init"),
    (42, "root", "python -m world.execute", "world"),
    (77, USER, "me --alone", "me"),
    (101, "you", "you", "you"),
    (133, "root", "love.service", "love"),
    (150, USER, "hope --daemon", "hope"),
    (162, "you", "trust", "trust"),
    (188, "momoi", "sunday_dinner", "momoi"),
    (201, "faust", "memories.db", "faust"),
    (230, "dad", "dad", "dad"),
    (256, "mom", "mom", "mom"),
    (271, "cat", "cat --purr", "cat"),
    (1679, USER, "heart", "heart"),
]


def pid(name: str) -> int:
    return next(p for p, _, _, n in PROCESSES if n == name)

MOON = [
    "     ###########",
    "  ###         #####",
    "                ####",
    "                  ###",
    "                  ####",
    "               ●  ####",
    "#                 ####",
    "#                ####",
    " ##             ####",
    "   ####     #######",
    "     ###########",
]
