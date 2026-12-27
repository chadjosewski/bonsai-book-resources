"""Teaching example. Run from a disposable copy of project/."""
from ifctester import ids

spec_ids = ids.Ids(title="Rheinhafen Quarter: handover data for maintainable equipment",
                   author="coordination@kmu-architekten.example", version="1.0", date="2027-11-01")
for ifc_class, label in (("IFCUNITARYEQUIPMENT", "Unitary equipment"), ("IFCFAN", "Fans")):
    spec = ids.Specification(name=f"{label}: handover data", ifcVersion=["IFC4"],
                             identifier=f"HO-{ifc_class[3:6]}")
    spec.applicability.append(ids.Entity(name=ifc_class))
    for pset, prop in (("Pset_ManufacturerTypeInformation", "Manufacturer"),
                       ("Pset_ManufacturerTypeInformation", "ModelLabel"),
                       ("Pset_ManufacturerOccurrence", "SerialNumber"),
                       ("Pset_ManufacturerOccurrence", "BarCode"),
                       ("Pset_Warranty", "WarrantyEndDate")):
        spec.requirements.append(ids.Property(propertySet=pset, baseName=prop, cardinality="required"))
    spec_ids.specifications.append(spec)
spec_ids.to_xml("RHQ-handover.ids")
print("written RHQ-handover.ids")
