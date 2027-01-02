"""Build the ignored local geography reference from the GeoNames Egypt dump."""
import io
import json
import sys
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL = "https://download.geonames.org/export/dump/EG.zip"
# Public GeoNames query IDs and English display labels, in configuration order.
SELECTION = [
    ('Cairo', [(360630, 'Cairo')], [(7799991, 'New Cairo')], [(11103393, 'Maadi'), (352262, 'Heliopolis')], []),
    ('Alexandria', [(361058, 'Alexandria')], [(362288, 'Abu Qir')], [], []),
    ('Port Said', [(358619, 'Port Said')], [(9075170, 'Port Fouad')], [], []),
    ('Suez', [(359796, 'Suez')], [(359541, 'Ain Sokhna')], [], []),
    ('Damietta', [(358048, 'Damietta')], [(356945, 'Faraskur')], [], []),
    ('Dakahlia', [(360761, 'Mansoura')], [(352181, 'Mit Ghamr')], [], []),
    ('Sharkia', [(359493, 'Zagazig')], [(358840, 'Bilbeis')], [], [(347227, 'Qaryat Tukh')]),
    ('Qalyubia', [(359280, 'Benha')], [(350789, 'Qalyub')], [], []),
    ('Kafr El-Sheikh', [(354502, 'Kafr El-Sheikh')], [(358108, 'Disuq')], [], []),
    ('Gharbia', [(347497, 'Tanta')], [(360829, 'El Mahalla El Kubra')], [], [(349053, 'Shubra Millis')]),
    ('Menoufia', [(349158, 'Shebin El Kom')], [(360048, 'Ashmun')], [], []),
    ('Beheira', [(358448, 'Damanhur')], [(355628, 'Idku')], [], []),
    ('Ismailia', [(361055, 'Ismailia')], [(357039, 'Fayid')], [], []),
    ('Giza', [(360995, 'Giza')], [(353219, '6th of October City')], [(7910354, 'Dokki')], []),
    ('Beni Suef', [(359173, 'Beni Suef')], [(358870, 'Biba')], [], []),
    ('Fayoum', [(361320, 'Fayoum')], [(355420, 'Itsa')], [], []),
    ('Minya', [(360686, 'Minya')], [(352951, 'Mallawi')], [], []),
    ('Asyut', [(359783, 'Asyut')], [(352913, 'Manfalut')], [], []),
    ('Sohag', [(347796, 'Sohag')], [(361661, 'Akhmim')], [], []),
    ('Qena', [(350550, 'Qena')], [(350422, 'Qus')], [], []),
    ('Luxor', [(360502, 'Luxor')], [(347422, 'Tud')], [], []),
    ('Aswan', [(359792, 'Aswan')], [(355635, 'Edfu')], [], []),
    ('Red Sea', [(361291, 'Hurghada')], [(352736, 'Marsa Alam')], [], []),
    ('New Valley', [(360923, 'Kharga')], [(351766, 'Mut')], [], []),
    ('Matrouh', [(352733, 'Marsa Matrouh')], [(347863, 'Siwah')], [], []),
    ('North Sinai', [(361546, 'El Arish')], [(410142, "Bi'r al 'Abd")], [], []),
    ('South Sinai', [(359678, 'El Tor')], [(349340, 'Sharm El Sheikh')], [], []),
]


def main():
    if len(sys.argv) > 1:
        archive = Path(sys.argv[1])
    else:
        with urlopen(URL, timeout=60) as response:
            archive = io.BytesIO(response.read())
    coords = {}
    with ZipFile(archive) as source, source.open("EG.txt") as stream:
        for line in stream:
            fields = line.decode("utf8").split(chr(9))
            if fields[8] == "EG" and fields[6] == "P":
                coords[int(fields[0])] = (float(fields[4]), float(fields[5]), fields[10])

    result = []
    for i, (name, *groups) in enumerate(SELECTION, 1):
        region = ("Urban Governorates" if i <= 4 else "Lower Egypt" if i <= 13
                  else "Upper Egypt" if i <= 22 else "Frontier Governorates")
        item = dict(id=i, governorate=name, administrative_center=groups[0][0][1], region=region)
        admin = coords[groups[0][0][0]][2]
        for key, places in zip(("cities","towns","districts","villages"), groups, strict=True):
            item[key] = []
            for code, label in places:
                lat, lon, area = coords[code]
                if admin != area:
                    raise ValueError(f"GeoNames area mismatch for {label}")
                item[key].append(dict(name=label, latitude=lat, longitude=lon,
                                      source=f"https://www.geonames.org/{code}/", approximate=True))
        result.append(item)
    target = Path("data/reference/egypt_geography.json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(f"Prepared {len(result)} governorates in {target}")


if __name__ == "__main__":
    main()
