import struct

def require(ok, msg):
    if not ok: raise ValueError(msg)

def iso_files(data):
    # ISO9660 primary volume descriptor, directory records; check both endians.
    p = 16*2048
    require(data[p:p+6] == b"\x01CD001", "PVD not found")
    def fields(r):
        le, be = struct.unpack_from("<I",r,2)[0], struct.unpack_from(">I",r,6)[0]
        sz, szbe = struct.unpack_from("<I",r,10)[0],struct.unpack_from(">I",r,14)[0]
        require(le==be and sz==szbe and le*2048+sz<=len(data), "Invalid ISO extent")
        return le*2048,sz
    found={}
    def walk(loc,sz,dirpath):
        end=loc+sz
        while loc<end:
            n=data[loc]
            if not n:
                loc=(loc//2048+1)*2048;continue
            r=data[loc:loc+n];loc+=n
            require(len(r)>=34 and loc<=end,"Invalid directory record")
            name=r[33:33+r[32]]
            if name in (b"\0",b"\1"):continue
            name=name.decode("ascii").split(";")[0].upper()
            path=dirpath+"/"+name
            off,size=fields(r)
            if r[25]&2: walk(off,size,path)
            else:
                require(path not in found,"Duplicate ISO path")
                found[path]=(off,size)
    walk(*fields(data[p+156:p+190]),"")
    return found



