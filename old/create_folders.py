import os, json

with open("current_job.txt","r") as cj:
    current_job=cj.read()



with open(current_job+".json", "r") as json_file:
    config = json.load(json_file)



def walk_dict(d, parent_path=()):
    for key, value in d.items():
        path = parent_path + (key,)
        yield path, value
        if isinstance(value, dict):
            yield from walk_dict(value, path)


def make_folder_structure(asset_type, asset_name):

    chars_to_remove = ",.(){}':"
    project_path = config["Path_Prefixes"]["Project_path"]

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

# Prop Char  Env  Vehi

#make_folder_structure("shot", "sh04")
#make_folder_structure("prop", "can")
make_folder_structure("char", "patrick")
