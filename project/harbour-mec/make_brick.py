"""Teaching example. Run from a disposable copy of project/."""
import ifcopenshell
import ifcopenshell.util.element as U
import ifcopenshell.util.system as S
from rdflib import Graph, Literal, Namespace, RDF

BRICK = Namespace("https://brickschema.org/schema/Brick#")
REF = Namespace("https://brickschema.org/schema/Brick/ref#")
RHQ = Namespace("urn:rheinhafen-quarter#")

model = ifcopenshell.open("harbour-mec/MEC-03-handover.ifc")
g = Graph()
g.bind("brick", BRICK)
g.bind("ref", REF)
g.bind("rhq", RHQ)

# The IFC project the references point into: its own node, with the project's ID and the file's
# location, as Brick's IFC example has it, not just a file name.
ifc_project = model.by_type("IfcProject")[0]
project = RHQ["ifc_project_MEC-03"]
g.add((project, RDF.type, REF.ifcProject))
g.add((project, REF.ifcProjectID, Literal(ifc_project.GlobalId)))
# A path relative to this Turtle file, as plain text: "file://./…" would put "." where a URI's host goes.
# Code that follows it resolves it from the graph's own folder, and checks the project ID it finds.
g.add((project, REF.ifcFileLocation, Literal("../MEC-03-handover.ifc")))

def node(element, brick_class):
    """A Brick entity for an IFC element, with a reference back to it by GlobalId."""
    subject = RHQ[element.Name.replace(" ", "_").replace("³", "3")]
    g.add((subject, RDF.type, brick_class))
    ifc = RHQ[f"ifc_{element.GlobalId}"]
    g.add((subject, REF.hasExternalReference, ifc))
    g.add((ifc, RDF.type, REF.IFCReference))
    g.add((ifc, REF.hasIfcProjectReference, project))
    g.add((ifc, REF.ifcName, Literal(element.Name)))
    g.add((ifc, REF.ifcGlobalID, Literal(element.GlobalId)))
    return subject

def point(parent, name, brick_class, series):
    subject = RHQ[name]
    g.add((subject, RDF.type, brick_class))
    g.add((parent, BRICK.hasPoint, subject))
    ts = RHQ[f"{name}_ts"]
    g.add((subject, REF.hasExternalReference, ts))
    g.add((ts, RDF.type, REF.TimeseriesReference))
    g.add((ts, REF.hasTimeseriesId, Literal(series)))
    return subject

ahu_element = next(e for e in model.by_type("IfcUnitaryEquipment") if e.Name == "AHU-01")
ahu = node(ahu_element, BRICK.AHU)
point(ahu, "AHU01_SAT", BRICK.Supply_Air_Temperature_Sensor, "ahu01_sat")
point(ahu, "AHU01_SAT_SP", BRICK.Supply_Air_Temperature_Setpoint, "ahu01_sat_sp")

supply = next(s for s in model.by_type("IfcDistributionSystem") if s.Name == "Office supply air")
for level in ("Level 1", "Level 2", "Level 3"):
    zone = RHQ[f"{level.replace(' ', '_')}_offices"]
    g.add((zone, RDF.type, BRICK.HVAC_Zone))
    point(zone, f"{level.replace(' ', '')}_ZAT", BRICK.Zone_Air_Temperature_Sensor, f"{level.replace(' ', '').lower()}_zat")
    for terminal in S.get_system_elements(supply):
        if terminal.is_a("IfcAirTerminal") and terminal.Name.startswith(level):
            diffuser = node(terminal, BRICK.Diffuser)
            g.add((ahu, BRICK.feeds, diffuser))
            g.add((diffuser, BRICK.feeds, zone))

g.serialize("harbour-mec/brick/RHQ-mechanical.ttl", format="turtle")
print(len(g), "triples:", len(set(g.subjects(RDF.type, BRICK.Diffuser))), "diffusers,",
      len(set(g.subjects(RDF.type, BRICK.HVAC_Zone))), "zones,",
      len(set(g.objects(None, BRICK.hasPoint))), "points")
