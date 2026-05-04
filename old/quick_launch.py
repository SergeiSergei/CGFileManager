import os,re,sys,json

with open("C:/Users/shaba/PycharmProjects/CGFileManager/current_job.txt","r") as cj:
    current_job=cj.read()



with open(current_job+".json", "r") as json_file:
    config = json.load(json_file)



shot_prefix=config["Path_Prefixes"]["Project_path"]


version=False


string= " ".join(sys.argv[1:])
print ("string is",sys.argv)

#### checking versions

if (string[-1]).isdigit():

    found_numbers = int(re.findall(r"\d+", string)[-1])
    version = f"v{found_numbers:02}"
    print("found version", version)

###### case of shot

if string[0].isdigit():

    shot_folder="Sh" + string[0].zfill(2)
    shot_prefix += "/scenes/" + shot_folder
    print (shot_folder)
    subfolders=string[2:]

###### case of asset

else:

    asset_type=string.split(" ")[0]
    shot_prefix += "/assets" + "/"+asset_type.capitalize()

    asset_first_letter=string.split(" ")[1][0].capitalize()

    print ("asset_first_letter",asset_first_letter)

    subfolders=asset_first_letter+string[2:]

subfolder_list= re.findall(r"[A-Z][a-z]*", subfolders)
subfolder_list=[el[0] for el in subfolder_list]

print (subfolder_list)
print ("shot_prefix",shot_prefix)

for el in subfolder_list:

    cur_dirs=os.listdir(shot_prefix)
    cur_dirs_dict={d[0]:d for d in cur_dirs}
    print (el, cur_dirs_dict)
    if el in cur_dirs_dict.keys():
        shot_prefix+="/"+cur_dirs_dict[el]
    else:
        break

if version:
    print (os.listdir(shot_prefix))
    if version in os.listdir(shot_prefix):
        shot_prefix+="/"+version

print(shot_prefix)

os.startfile(shot_prefix)





