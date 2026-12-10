import json, struct, sys
d = open(sys.argv[1],'rb').read()
jl = struct.unpack('<I', d[12:16])[0]
j = json.loads(d[20:20+jl])
print("meshes", [(m['name'], len(m['primitives'])) for m in j['meshes']])
print("skins", [(s.get('name'), len(s['joints'])) for s in j.get('skins',[])])
print("animations", [(a['name'], len(a['channels'])) for a in j.get('animations',[])])
print("materials", [(m['name'], m.get('alphaMode','OPAQUE'), sorted(k for k in m.get('pbrMetallicRoughness',{}).keys()), 'normal' in m) for m in j['materials']])
bv = j['bufferViews']
print("images:")
tot=0
for i,im in enumerate(j.get('images',[])):
    b = bv[im['bufferView']]['byteLength']; tot+=b
    print("  ",i, im.get('name'), im.get('mimeType'), round(b/1024),"KB")
print("image total MB", round(tot/1e6,1))
