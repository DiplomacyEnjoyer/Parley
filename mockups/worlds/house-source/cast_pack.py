"""Put the characters where the villa page finds them: python cast_pack.py <folder with england.glb and so on> <site folder>"""
import base64, glob, json, os, sys

for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.glb"))):
    n = os.path.basename(f)[:-4]
    json.dump({"glb": base64.b64encode(open(f, "rb").read()).decode()}, open(os.path.join(sys.argv[2], f"cast_{n}.json"), "w"))
    print(n)
