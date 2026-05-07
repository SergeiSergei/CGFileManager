import os,re,sys,json
from datetime import datetime
import subprocess

with open("C:/Users/shaba/PycharmProjects/CGFileManager/configs/current_job.txt","r") as cj:
    current_job=cj.read()

with open("C:/Users/shaba/PycharmProjects/CGFileManager/configs/"+current_job+".json", "r") as json_file:
    config = json.load(json_file)

#path_prefix="C:/Users/shaba/Documents/projects/usd/3d"
project_path = config["Path_Prefixes"]["Project_path"]
path_prefix=config["Path_Prefixes"]["Project_path"]
version=False

to_open=sys.argv[1]!="ce"
to_create=sys.argv[1]=="ce"

asset_type_list=config["Asset_type_prefixes"].keys()
asset_type_list = [item.lower() for item in asset_type_list]


print("string is", sys.argv)


def open_folder():

    global path_prefix
    global version
    
    
    
    string = " ".join(sys.argv[1:])

    #### checking versions

    if (string[-1]).isdigit():

        found_numbers = int(re.findall(r"\d+", string)[-1])
        version = f"v{found_numbers:02}"
        print("found version", version)


    ####### case of wip
    
   
    
    ####### case of config

    ###### case of shot

    if string[0].isdigit():

        shot_folder="Sh" + string[0].zfill(2)
        path_prefix += "/scenes/" + shot_folder
        print (shot_folder)
        subfolders=string[2:]

    ###### case of asset
    
    print ("arg, asset type list",sys.argv[1],asset_type_list)

    if sys.argv[1] in asset_type_list:
        parts = string.split(" ")
        asset_type = parts[0]
        path_prefix += "/assets" + "/" + asset_type.capitalize()
        # Join all parts after asset_type — no spaces so camelCase regex works correctly
        subfolders = parts[1] + "".join(parts[2:])

        # Parse camelCase segments (e.g. "GaMounds" -> ["Ga", "Mounds"], "ReMa" -> ["Re", "Ma"])
    subfolder_list = re.findall(r"[A-Z][a-z]*", subfolders)
    print("subfolder_list", subfolder_list)
    print("path_prefix", path_prefix)

    for el in subfolder_list:
        cur_dirs = os.listdir(path_prefix)
        matched = next((d for d in cur_dirs if d.lower().startswith(el.lower())), None)
        print(el, cur_dirs)
        if matched:
            path_prefix += "/" + matched
        else:
            break

    if version:
        print(os.listdir(path_prefix))
        if version in os.listdir(path_prefix):
            path_prefix += "/" + version

    print(path_prefix)
    os.startfile(path_prefix)
    


def walk_dict(d, parent_path=()):
    for key, value in d.items():
        path = parent_path + (key,)
        yield path, value
        if isinstance(value, dict):
            yield from walk_dict(value, path)


def make_folder_structure(asset_type, asset_name,config):

    chars_to_remove = ",.(){}':"
    

    asset_type = asset_type.capitalize()
    asset_name = asset_name.capitalize()
    path_prefix = config["Path_Prefixes"][asset_type]

    folder_structure = config["Folder_structures"][path_prefix]

    asset_type_prefixes = config["Asset_type_prefixes"]

    asset_type_prefix = asset_type_prefixes[asset_type]

    path_to_open= project_path + "/" + path_prefix + asset_type_prefix + "/" + asset_name


    for path, value in walk_dict(folder_structure):

        path = str(path)
        path = path.translate(str.maketrans("", "", chars_to_remove))

        path = path.split(" ")

        if path:

            for i in range(0, len(path) + 1):

                #print("asset type", asset_type)

                folder_path = project_path + "/" + path_prefix + asset_type_prefix + "/" + asset_name + "/" + "/".join(
                    path[0:i])


                try:
                    print (folder_path)
                    os.mkdir(folder_path)
                except:
                    print("didn't make", folder_path)
                    pass



            if "." in value:
                value=value.replace("<asset_name>",asset_name)
                print (folder_path,value.replace("<asset_name>",asset_name))

                with open(folder_path + "/" + value, "w") as file:
                    file.write("")
                    file.close()


    os.startfile(path_to_open)


#string = {"asset_type": "prop", "asset_name": "tree"}
#string = ("shot", "sh03")

#make_folder_structure("shot", "sh04")

def create_folders():

    asset_type=sys.argv[2]
    asset_name=sys.argv[3]

    make_folder_structure(asset_type, asset_name,config)
    
    
def open_config():
    
    subprocess.Popen(["C:/Program Files (x86)/Notepad++/notepad++.exe", f"C:/Users/shaba/PycharmProjects/CGFileManager/configs/"+current_job+".json"])
    
    
def open_wip():
    
    wip_folder="/".join(project_path.split("/")[:-1]) + "/wip"    
    if  not os.path.exists(wip_folder):
        os.mkdir(wip_folder)
    
        
    if sys.argv[1]=="wipt":
        today = datetime.today().strftime("%d%m%y")
        wip_folder+="/"+today        
        
    
    if  not os.path.exists(wip_folder):
        os.mkdir(wip_folder)
    os.startfile(wip_folder)

def open_project():
    proj="/".join(project_path.split("/")[:-1])
    os.startfile(proj)


if sys.argv[1]=="wipt" or sys.argv[1]=="wip" : open_wip()

if sys.argv[1]=="config" : open_config()

if sys.argv[1]=="root" : open_project()

if sys.argv[1]=="ce" : create_folders()

if sys.argv[1] in asset_type_list or sys.argv[1].isdigit() : open_folder()








