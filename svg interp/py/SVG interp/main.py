import xml.etree.ElementTree as ET
from interp.basic_interp import *

#tree = ET.parse("svg/line.svg")

#print(tree.getroot())

terp = basic_interp(has_turle=True)
terp.interp_svg("svg/equation (1).svg")
terp.end_turtle()
