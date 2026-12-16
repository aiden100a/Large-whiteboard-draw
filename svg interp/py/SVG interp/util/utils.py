import xml.etree.ElementTree as ET

class utils:
    def find_element_by_prop(tree:ET.Element,prop:str,value:str) -> ET.Element:
        return tree.find(".//*[@"+prop+"='"+value+"']")