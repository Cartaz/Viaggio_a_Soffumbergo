"""Extract selected official DBTsped shapefile layers without modifying Eagle ZIP.

The complete official outer Eagle.fvg archive is kept as supplied. The nested
DBS_FVG.zip is previously extracted locally with CRC/SHA256. This utility
extracts ONLY the layers necessary for regional village environment review.
All source hashes are emitted to a private results/ report, not GitHub.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from pyproj import CRS,Transformer

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_SOURCE=ROOT/"results/eagle_bundle/dbsped_official_20261111_v1/DBS_FVG.zip"
LAYERS=("DBS_EDIFICATO","DBS_EDIFICATOINTEGRAZIONE","DBS_AREASTRADALE",
        "DBS_AREAFORESTALE","DBS_AREAVERDE","DBS_COLTAGR_PRAT_PASC_INC")
EXTS=(".shp",".shx",".dbf",".prj",".cpg")
MAX_BYTES=5_000_000_000


def extract(source:Path,output:Path,layers=LAYERS):
    source=source.resolve()
    output=output.resolve()
    if output.exists() or output.with_name(output.name+".partial").exists():
        raise FileExistsError("Never overwrite regional dataset evidence")
    if not source.is_file() or not zipfile.is_zipfile(source):
        raise ValueError("Verified nested DBTsped ZIP not available")
    chosen=set(layers)
    if not chosen or not chosen.issubset(LAYERS):
        raise ValueError("Unsupported regional source layer")
    partial=output.with_name(output.name+".partial")
    with zipfile.ZipFile(source) as z:
        listing={n.filename:n for n in z.infolist()}
        targets=[]
        for layer in sorted(chosen):
            for ext in EXTS:
                name=layer+ext
                if name not in listing:
                    raise FileNotFoundError("Official shapefile component absent: "+name)
                info=listing[name]
                if info.file_size>MAX_BYTES or info.is_dir() or info.flag_bits&1:
                    raise ValueError("Unsafe or encrypted regional shapefile member")
                targets.append(info)
        if sum(x.file_size for x in targets)>MAX_BYTES:
            raise ValueError("Exceeded bounded extraction maximum")
        partial.mkdir(parents=True,exist_ok=False)
        metadata={"complete":False,"source_zip":str(source),"source_zip_bytes":source.stat().st_size,
                  "format":"official DBTsped Esri Shapefile", "components":[],
                  "horizontal_target_crs":"EPSG:6708", "declared_layer_crs":{}}
        for info in targets:
            file=partial/info.filename
            hasher=hashlib.sha256()
            size=0
            with z.open(info) as src,file.open("xb") as dest:
                for block in iter(lambda:src.read(4*1024*1024),b""):
                    dest.write(block)
                    hasher.update(block);size+=len(block)
            if size!=info.file_size:
                raise ValueError("ZIP member size mismatch "+info.filename)
            if info.filename.endswith(".prj"):
                # DBTsped's actual Esri .prj is ETRS89/UTM33, not EPSG:6708.
                # Do not assert the files are RDN2008 from their download label.
                layer_crs=CRS.from_wkt(file.read_text(errors="replace"))
                epsg=layer_crs.to_epsg()
                if epsg not in (25833,6708):
                    raise ValueError(f"Unexpected native DBTsped CRS: {epsg} {info.filename}")
                transformer=Transformer.from_crs(
                    layer_crs,CRS.from_epsg(6708),always_xy=True,
                    allow_ballpark=False)
                checks=[]
                for e,n in ((370000.,5110000.),(380000.,5114000.)):
                    x,y=transformer.transform(e,n)
                    shift=((x-e)**2+(y-n)**2)**.5
                    if shift>0.5:
                        raise ValueError("Regional coordinate transform displacement exceeds 0.5m")
                    checks.append(shift)
                metadata["declared_layer_crs"][info.filename]={
                    "epsg":epsg,"source":"original Esri .prj",
                    "target_epsg":6708,"transformer":transformer.description,
                    "observed_probe_shift_m":checks,
                    "must_transform_footprints":True}

            metadata["components"].append({"name":info.filename,"bytes":size,
                "sha256":hasher.hexdigest(),"zip_crc32":f"{info.CRC:08x}"})
            print("EXTRACTED",info.filename,size,flush=True)
    metadata["complete"]=True
    (partial/"manifest.json").write_text(json.dumps(metadata,indent=2),encoding="utf-8")
    partial.rename(output)
    print("COMPLETE",output,"files",len(targets),flush=True)
    return metadata


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source",type=Path,default=DEFAULT_SOURCE)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    extract(args.source,args.output)


if __name__=="__main__":
    main()
