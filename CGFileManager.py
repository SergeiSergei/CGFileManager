import os
import re
import sys
import json
import shutil
import subprocess
from datetime import datetime


# ─── Config Loading ────────────────────────────────────────────────────────────

CONFIG_DIR = "C:/Users/shaba/PycharmProjects/CGFileManager/configs"
TEMPLATE_NAME = "config_template"
CURRENT_JOB_FILE = f"{CONFIG_DIR}/current_job.txt"

def show_help() -> None:
    """List all available commands."""
    print("""
Commands:
  help                         Show this list
  current                      Show the active project and its path
  job                          List projects and pick one to switch to
  job <name|number>            Switch to a project directly
  new <name> [path]            Create a new project from config_template.json
  setup                        Create wip / 3d / useful / ref folders for the active project
  root                         Open the project root folder
  wip                          Open the WIP folder
  wipt                         Open today's dated WIP folder (ddmmyy)
  config                       Open the active project's config in Notepad++
  ce <asset_type> <name>       Create the folder structure for a new asset
  <asset_type> <Name> [ver]    Open an asset folder, e.g. char HeroRobot 3
  <shot_number> [Folders] [ver]  Open a shot folder, e.g. 1 Animation 2
""")
    if asset_types:
        print("Asset types:", ", ".join(asset_types))
    input("Press Enter to close...")



def load_config() -> tuple:
    """
    Load the active job config from disk.
    Returns ({}, None) if no job is active yet, so the 'new' and 'job'
    commands still work on a fresh install.
    """
    try:
        with open(CURRENT_JOB_FILE, "r") as f:
            job = f.read().strip()
        with open(f"{CONFIG_DIR}/{job}.json", "r") as f:
            return json.load(f), job
    except (FileNotFoundError, json.JSONDecodeError):
        return {}, None


config, current_job = load_config()

project_path: str = config.get("Path_Prefixes", {}).get("Project_path", "")
asset_types: list[str] = [k.lower() for k in config.get("Asset_type_prefixes", {}).keys()]

def fail(message: str) -> None:
    """Print a message and keep the window open until Enter is pressed."""
    print(message)
    input("Press Enter to close...")


def require_job() -> bool:
    """Guard for commands that need an active job."""
    if not current_job:
        print("No active project. Use 'job <name>' to switch or 'new <name> [path]' to create one.")
        return False
    return True


# ─── Folder Navigation ─────────────────────────────────────────────────────────

def resolve_path_from_args() -> str:
    """
    Build a filesystem path from CLI arguments.
    Supports shot folders (numeric prefix) and asset type folders.
    Appends a version subfolder if a number is found at the end of the args.
    """
    path = project_path
    string = " ".join(sys.argv[1:])
    version = None

    # Detect trailing version number, e.g. "char Hero 3" → v03
    if string[-1].isdigit():
        found = re.findall(r"\d+", string)
        version = f"v{int(found[-1]):02d}"

    # Shot folder: starts with a digit, e.g. "1 Animation"
    if sys.argv[1].isdigit():
        shot_folder = "Sh" + sys.argv[1].zfill(2)
        path += f"/scenes/{shot_folder}"
        subfolders = string[2:]

    # Asset folder: starts with a known asset type, e.g. "char HeroRobot"
    elif sys.argv[1] in asset_types:
        parts = string.split(" ")
        asset_type = parts[0].capitalize()
        path += f"/assets/{asset_type}"
        subfolders = parts[1] + "".join(parts[2:])

    else:
        return path

    # Walk subfolder tokens matched by CamelCase parts
    for token in re.findall(r"[A-Z][a-z]*", subfolders):
        entries = os.listdir(path)
        match = next((d for d in entries if d.lower().startswith(token.lower())), None)
        if match:
            path += f"/{match}"
        else:
            break

    if version and version in os.listdir(path):
        path += f"/{version}"

    return path


def open_folder() -> None:
    """Resolve and open the target folder in Explorer."""
    if not require_job():
        return
    path = resolve_path_from_args()
    print("Opening:", path)
    os.startfile(path)


# ─── Folder Creation ───────────────────────────────────────────────────────────

def walk_dict(d: dict, parent_path: tuple = ()) -> tuple:
    """Recursively yield (path_tuple, value) pairs from a nested dict."""
    for key, value in d.items():
        path = parent_path + (key,)
        yield path, value
        if isinstance(value, dict):
            yield from walk_dict(value, path)


def make_folder_structure(asset_type: str, asset_name: str) -> None:
    """
    Create the full folder structure for a new asset based on the config,
    then open the asset's root folder.
    """
    CHARS_TO_STRIP = ",.(){}':"

    asset_type = asset_type.capitalize()
    asset_name = asset_name.capitalize()

    path_prefix = config["Path_Prefixes"][asset_type]
    folder_structure = config["Folder_structures"][path_prefix]
    type_prefix = config["Asset_type_prefixes"][asset_type]
    asset_root = f"{project_path}/{path_prefix}{type_prefix}/{asset_name}"

    for path_tuple, value in walk_dict(folder_structure):
        # Convert tuple to a clean list of folder name tokens
        path_str = str(path_tuple).translate(str.maketrans("", "", CHARS_TO_STRIP))
        segments = path_str.split()

        for i in range(len(segments) + 1):
            folder_path = asset_root + "/" + "/".join(segments[:i])
            os.makedirs(folder_path, exist_ok=True)

        # If the leaf value is a filename, create an empty placeholder file
        if isinstance(value, str) and "." in value:            
            
            filename = (
                value
                .replace("<asset_name>", asset_name)
                .replace("<project>", current_job)
            )
            
            filepath = os.path.join(folder_path, filename)
            print("Creating file:", filepath)
            open(filepath, "w").close()

    os.startfile(asset_root)


def create_folders() -> None:
    """Entry point for the 'ce' command: create asset folder structure."""
    if not require_job():
        return
    asset_type = sys.argv[2]
    asset_name = sys.argv[3]
    make_folder_structure(asset_type, asset_name)


# ─── Project Switching / Creation ──────────────────────────────────────────────

def list_jobs() -> list[str]:
    """Return the names of all job configs (excluding the template)."""
    if not os.path.isdir(CONFIG_DIR):
        return []
    return sorted(
        os.path.splitext(f)[0]
        for f in os.listdir(CONFIG_DIR)
        if f.endswith(".json") and os.path.splitext(f)[0] != TEMPLATE_NAME
    )


def set_current_job(name: str) -> None:
    """Write the active job name to current_job.txt."""
    with open(CURRENT_JOB_FILE, "w") as f:
        f.write(name)


def switch_job() -> None:
    """
    'job'              → numbered list, then prompts for a number or name
    'job <name|num>'   → switch directly without prompting
    """
    jobs = list_jobs()
    if not jobs:
        print("No projects yet. Create one with: new <name> [path]")
        return

    if len(sys.argv) >= 3:
        query = sys.argv[2].strip()
    else:
        print("Projects:")
        for i, j in enumerate(jobs, 1):
            print(f"  {i}. {'*' if j == current_job else ' '} {j}")
        query = input("Select number or name (Enter to cancel): ").strip()
        if not query:
            return

    # Number from the list
    if query.isdigit() and 1 <= int(query) <= len(jobs):
        chosen = jobs[int(query) - 1]
        set_current_job(chosen)
        print(f"Switched to: {chosen}")
        return

    # Name or unique prefix, case-insensitive
    exact = [j for j in jobs if j.lower() == query.lower()]
    matches = exact or [j for j in jobs if j.lower().startswith(query.lower())]

    if len(matches) == 1:
        set_current_job(matches[0])
        print(f"Switched to: {matches[0]}")
    elif not matches:
        print(f"No project matching '{query}'.")
    else:
        print(f"'{query}' is ambiguous: {', '.join(matches)}")




def new_job() -> None:
    """
    'new <name> [parent_path]'

    Creates:
        parent_path/<name>/3d
        parent_path/<name>/wip
        parent_path/<name>/ref
        parent_path/<name>/useful
    """

    if len(sys.argv) < 3:
        fail("Usage: new <name> [parent_path]")
        return

    name = sys.argv[2]
    template_path = f"{CONFIG_DIR}/{TEMPLATE_NAME}.json"
    new_config_path = f"{CONFIG_DIR}/{name}.json"

    if not os.path.exists(template_path):
        fail(f"Template not found: {template_path}")
        return

    if os.path.exists(new_config_path):
        fail(f"Project '{name}' already exists.")
        return

    # Load template
    with open(template_path, "r") as f:
        raw = f.read().replace("<job_name>", name)

    new_config = json.loads(raw)

    # Get parent directory
    if len(sys.argv) >= 4:
        parent_path = " ".join(sys.argv[3:])
    else:
        parent_path = input(
            "Project parent folder (e.g. C:/projects): "
        ).strip()

    if not parent_path:
        fail("A project parent folder is required.")
        return

    parent_path = os.path.normpath(parent_path)

    # Build project directory directly under parent_path
    project_root = os.path.join(parent_path, name)
    project_3d_path = os.path.join(project_root, "3d")

    # Update config
    new_config["Path_Prefixes"]["Project_path"] = project_3d_path.replace("\\", "/")

    # Save config
    with open(new_config_path, "w") as f:
        json.dump(new_config, f, indent=4)

    # Set active project
    set_current_job(name)

    # Create folder structure
    setup_project(project_3d_path)

    print(f"Created project: {name}")
    print(f"Project root: {project_root}")

    os.startfile(project_root)




# ─── Utility Commands ──────────────────────────────────────────────────────────

def open_config() -> None:
    """Open the current job's config JSON in Notepad++."""
    if not require_job():
        return
    config_path = f"{CONFIG_DIR}/{current_job}.json"
    subprocess.Popen(["C:/Program Files (x86)/Notepad++/notepad++.exe", config_path])


def open_wip() -> None:
    """
    Open (or create) the WIP folder.
    If command is 'wipt', navigate into a today-dated subfolder.
    """
    if not require_job():
        return
    wip_folder = "/".join(project_path.split("/")[:-1]) + "/wip"
    os.makedirs(wip_folder, exist_ok=True)

    if sys.argv[1] == "wipt":
        today = datetime.today().strftime("%d%m%y")
        wip_folder += f"/{today}"
        os.makedirs(wip_folder, exist_ok=True)

    os.startfile(wip_folder)


def open_project() -> None:
    """Open the project root folder (one level above project_path)."""
    if not require_job():
        return
    root = "/".join(project_path.split("/")[:-1])
    os.startfile(root)


def setup_project(path=None) -> None:
    """Create standard top-level project folders."""

    if path is None:
        if not require_job():
            return
        path = project_path

    project_root = os.path.dirname(path.rstrip("/\\"))

    for folder in ["3d", "wip", "useful", "ref"]:
        folder_path = os.path.join(project_root, folder)
        os.makedirs(folder_path, exist_ok=True)

    print("Project setup complete:", project_root)


def show_current() -> None:
    """Print the active project and its path."""
    if current_job:
        print(f"Active project: {current_job}\nPath: {project_path}")
    else:
        print("No active project.")


# ─── Command Dispatch ──────────────────────────────────────────────────────────

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: script.py <command> [args...]")
        print("Commands: wip, wipt, config, root, ce, setup, job [name], new <name> [path], current")
        return

    command = sys.argv[1]

    dispatch = {
        "help":    show_help,
        "wip":     open_wip,
        "wipt":    open_wip,
        "config":  open_config,
        "root":    open_project,
        "ce":      create_folders,
        "setup":   setup_project,
        "job":     switch_job,
        "new":     new_job,
        "current": show_current,
    }

    if command in dispatch:
        dispatch[command]()
    elif command in asset_types or command.isdigit():
        open_folder()
    else:
        print(f"Unknown command: '{command}'")


if __name__ == "__main__":
    main()