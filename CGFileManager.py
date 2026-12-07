import os
import re
import sys
import json
import subprocess
from datetime import datetime


# ─── Config Loading ────────────────────────────────────────────────────────────

def load_config() -> dict:
    """Load the active job config from disk."""
    config_dir = "C:/Users/shaba/PycharmProjects/CGFileManager/configs"

    with open(f"{config_dir}/current_job.txt", "r") as f:
        current_job = f.read().strip()

    with open(f"{config_dir}/{current_job}.json", "r") as f:
        return json.load(f), current_job


config, current_job = load_config()

project_path: str = config["Path_Prefixes"]["Project_path"]
asset_types: list[str] = [k.lower() for k in config["Asset_type_prefixes"].keys()]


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
            filename = value.replace("<asset_name>", asset_name)
            filepath = os.path.join(folder_path, filename)
            print("Creating file:", filepath)
            open(filepath, "w").close()

    os.startfile(asset_root)


def create_folders() -> None:
    """Entry point for the 'ce' command: create asset folder structure."""
    asset_type = sys.argv[2]
    asset_name = sys.argv[3]
    make_folder_structure(asset_type, asset_name)


# ─── Utility Commands ──────────────────────────────────────────────────────────

def open_config() -> None:
    """Open the current job's config JSON in Notepad++."""
    config_path = f"C:/Users/shaba/PycharmProjects/CGFileManager/configs/{current_job}.json"
    subprocess.Popen(["C:/Program Files (x86)/Notepad++/notepad++.exe", config_path])


def open_wip() -> None:
    """
    Open (or create) the WIP folder.
    If command is 'wipt', navigate into a today-dated subfolder.
    """
    wip_folder = "/".join(project_path.split("/")[:-1]) + "/wip"
    os.makedirs(wip_folder, exist_ok=True)

    if sys.argv[1] == "wipt":
        today = datetime.today().strftime("%d%m%y")
        wip_folder += f"/{today}"
        os.makedirs(wip_folder, exist_ok=True)

    os.startfile(wip_folder)


def open_project() -> None:
    """Open the project root folder (one level above project_path)."""
    root = "/".join(project_path.split("/")[:-1])
    os.startfile(root)

def setup_project():

    project_root="/".join(
        project_path.split(
                          "/")[0:-1]
                           )

    folders=["wip","3d","useful","ref"]

    for f in folders:
        try:
            os.mkdir(project_root+"/"+f)
        except:
            pass

    print ("setup")
    print (project_root)

# ─── Command Dispatch ──────────────────────────────────────────────────────────

def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: script.py <command> [args...]")
        return

    command = sys.argv[1]

    dispatch = {
        "wip":    open_wip,
        "wipt":   open_wip,
        "config": open_config,
        "root":   open_project,
        "ce":     create_folders,
        "setup":  setup_project
        }

    if command in dispatch:
        dispatch[command]()
    elif command in asset_types or command.isdigit():
        open_folder()
    else:
        print(f"Unknown command: '{command}'")


if __name__ == "__main__":
    main()