"""Teaching example. Run from a disposable copy of project/."""
import sys
import pandas
from rdflib import Graph, Literal

graph = Graph().parse("harbour-mec/brick/RHQ-mechanical.ttl")
trend = pandas.read_csv("harbour-mec/brick/RHQ-trend-2028-01-10.csv", parse_dates=["timestamp"])
guid = sys.argv[1]   # an air terminal's GlobalId, as Bonsai shows it

query = """
PREFIX brick: <https://brickschema.org/schema/Brick#>
PREFIX ref: <https://brickschema.org/schema/Brick/ref#>
SELECT ?diffuser ?source ?zone ?sensor ?series WHERE {
    ?diffuser ref:hasExternalReference/ref:ifcGlobalID ?guid .
    ?source brick:feeds ?diffuser .
    ?diffuser brick:feeds ?zone .
    { ?zone brick:hasPoint ?sensor } UNION { ?source brick:hasPoint ?sensor }
    ?sensor a ?kind ; ref:hasExternalReference/ref:hasTimeseriesId ?series .
    FILTER (?kind IN (brick:Zone_Air_Temperature_Sensor, brick:Supply_Air_Temperature_Sensor))
}"""
rows = list(graph.query(query, initBindings={"guid": Literal(guid)}))
if not rows:
    sys.exit(f"{guid}: not in this graph. It's made from MEC-03-handover.ifc: a GlobalId from a later "
             f"issue needs the reviewed old-to-new mapping first, or it's the wrong element")
for row in rows:
    values = trend[str(row.series)]
    working = trend[(trend.timestamp.dt.day_of_week < 5) & trend.timestamp.dt.hour.between(8, 18)]
    print(f"{row.sensor.split('#')[1]:<14} {row.series:<12} mean {values.mean():5.1f} °C, "
          f"max {values.max():5.1f} °C, working hours over 24 °C: {(working[str(row.series)] > 24).sum()} h")
