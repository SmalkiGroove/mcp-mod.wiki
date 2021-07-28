import os, sys, re
# Non-native libraries below. Run 'pip install --upgrade pip' then 'pip install jinja2 pillow'.
from jinja2 import Environment, FileSystemLoader
from PIL import Image

# Paths definitions #############################
mod_info = 'C:\\Users\\chape\\Documents\\My Games\\Gas Powered Games\\Supreme Commander Forged Alliance\\mods\\MCP\\mod_info.lua'
mod_folder = os.path.dirname(mod_info)
current_path = os.path.dirname(os.path.abspath(__file__))
doc_path = os.path.dirname(current_path)
icon_size = (64,64)
#################################################

# Setup jinja environment #######################
template_loader = FileSystemLoader(os.path.join(current_path, "templates"))
jinja = Environment(loader=template_loader)
units_tpl = jinja.get_template("unit.j2")

# DOC : This function transforms a blueprint into a python dictionnary
def format_bp(content):
    content = re.sub(r"(--|#).*", "", content)                              # remove commented lines
    content = re.sub(r"<LOC[^>]+>", "", content)                            # remove LOC balises
    content = re.sub(r"[A-Za-z_-]+[ ]*{" , r"{", content)                   # remove 'UnitBlueprint', 'Sound', that break the dict format
    content = re.sub(r"([A-Za-z0-9_-]+)[ ]*=" , r"'\1' :", content)         # quote keys and colon separator => "Damage = 100" becomes "'Damage' : 100"
    content = re.sub(r"({|})(,)?([\s]*){", r"\1\2\3'a':{", content)         # add keys before sets of sets otherwise it is not serializable
    content = content.replace("true", "True").replace("false", "False")     # capital letter for python
    return content

# DOC : This function takes a unit name and generates the markdown file from its blueprint
def render_unit(name):
    unit_file = open(os.path.join(mod_folder, "units/{0}/{0}_unit.bp".format(name)))
    unit_content = format_bp(unit_file.read())
    unit_file.close()
    try:
        unit_bp = eval(unit_content)
    except SyntaxError as err:
        print(unit_content)
        sys.exit("Failed to serialize blueprint from unit {}\nError : {}".format(name, err))
    unit_md = units_tpl.render(id=name,bp=unit_bp)
    unit_doc = open(os.path.join(doc_path, "units/{}.md".format(name)), 'w')
    unit_doc.write(unit_md)
    unit_doc.close()

# DOC : This function generates units icons as png
def convert_icon(name):
    icon_file = os.path.join(mod_folder, "textures/ui/common/icons/units/{}_icon.dds".format(name))
    target_file = os.path.join(doc_path, "images/icons/{}_icon.png".format(name))
    try:
        with Image.open(icon_file) as dds_icon:
            dds_icon.thumbnail(icon_size)
            dds_icon.save(target_file)
    except:
        pass

def convert_straticons():
    dds_path = os.path.join(doc_path, "images/straticons/dds")
    for icon in os.listdir(dds_path):
        try:
            with Image.open("{}/{}".format(dds_path,icon)) as dds_icon:
                dds_icon.save("{}/../{}".format(dds_path,icon).replace("dds","png"))
        except:
            pass


#############
# Main script
units = os.listdir(os.path.join(mod_folder, "units"))
for unit in units:
    print("Render unit doc : " + unit)
    render_unit(unit)
    # convert_icon(unit)
# convert_straticons()

print("All done !")