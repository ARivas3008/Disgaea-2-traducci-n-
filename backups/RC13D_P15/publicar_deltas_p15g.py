#!/usr/bin/env python3
"""Publica el ZIP acumulativo P15G exacto en la rama existente de GitHub.

Requiere Python 3.9+ y Git autenticado para el repositorio. No modifica main,
no usa force-push ni contiene credenciales. Solo sube el paquete de deltas.
"""
import argparse
import hashlib
import pathlib
import re
import shutil
import subprocess
import tempfile
import zipfile

REPO = "https://github.com/ARivas3008/Disgaea-2-traducci-n-.git"
BRANCH = "rc12u-espaciado-nativo"
ARCHIVE = "Disgaea2_RC13D_P15G_Deltas_y_Fuentes_Acumulativos.zip"
SHA = "83752e47d1fa1ef2a0970921457fe5ffe76168b7d0437a543a5c7fd86e0f505c"
SIZE = 29111862
DEST = pathlib.Path("backups/RC13D_P15/paquete_acumulativo")
def require(ok, message):
    if not ok:
        raise ValueError(message)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def check_archive(path):
    require(path.stat().st_size == SIZE and digest(path.read_bytes()) == SHA,
            "No es el ZIP acumulativo P15G exacto.")
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == 70 and z.testzip() is None,
                "Inventario o CRC ZIP incorrecto.")
        pins = {}
        for line in z.read("SHA256SUMS.txt").decode("utf8").splitlines():
            h, name = line.split("  ", 1)
            n = pathlib.PurePosixPath(name)
            require(re.fullmatch("[0-9a-f]{64}", h) and not n.is_absolute()
                    and ".." not in n.parts and "\\" not in name and name not in pins,
                    "Manifiesto inválido.")
            pins[name] = h
        require(set(pins) == set(names)-{"SHA256SUMS.txt"}, "Inventario SHA incompleto.")
        for name, h in pins.items():
            require(digest(z.read(name)) == h, "SHA incorrecto: "+name)
        require(sum(n.endswith(".d2p.gz") for n in names) == 41, "Faltan deltas.")
        return {name:z.read(name) for name in names}
def git(root, *args, capture=False):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          text=True, stdout=subprocess.PIPE if capture else None).stdout
def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=pathlib.Path)
    p.add_argument("--verify-only", action="store_true",
                   help="Verificar sin clonar ni subir archivos.")
    args = p.parse_args()
    src = args.zip.resolve()
    files = check_archive(src)
    print("70/70 miembros íntegros; 41 deltas D2DP1; SHA-256 exacto.")
    if args.verify_only:
        return
    require(shutil.which("git"), "Instala Git y autentícate antes de continuar.")
    with tempfile.TemporaryDirectory(prefix="disgaea-p15g-") as tmp:
        root = pathlib.Path(tmp)/"repo"
        subprocess.run(["git", "clone", "--depth", "1", "--single-branch",
                        "--branch", BRANCH, REPO, str(root)], check=True)
        require(git(root,"branch","--show-current",capture=True).strip()==BRANCH,
                "Rama incorrecta.")
        # Publish exact ZIP, unpacked deltas, source, and QA. Never silently replace
        # a previous, different binary at the same path.
        payload = {DEST/ARCHIVE:src.read_bytes()}
        payload.update({DEST/"fuentes"/name:data for name,data in files.items()})
        for rel, data in payload.items():
            target = root/rel
            require(not target.is_symlink(), "Enlace inesperado: "+str(rel))
            if target.exists():
                require(target.is_file() and target.read_bytes()==data,
                        "Conflicto con archivo existente: "+str(rel))
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data)
        git(root,"add","-f","--",DEST.as_posix())
        for rel,data in payload.items():
            staged = subprocess.check_output(["git","-C",str(root),"show",":"+rel.as_posix()])
            require(digest(staged)==digest(data),"Git alteró los bytes: "+str(rel))
        staged_changes = git(root,"diff","--cached","--name-only",capture=True).strip()
        if staged_changes:
            git(root,"commit","-m","Publicar paquete acumulativo P15G completo y verificado")
            git(root,"push","origin","HEAD:refs/heads/"+BRANCH)
        commit=git(root,"rev-parse","HEAD",capture=True).strip()
        remote=git(root,"ls-remote","origin","refs/heads/"+BRANCH,capture=True).split()
        require(bool(remote) and remote[0]==commit,"No se confirmó el commit remoto.")
        # Read each file from the committed tree to verify the exact objects.
        for rel,data in payload.items():
            stored=subprocess.check_output(["git","-C",str(root),"show",commit+":"+rel.as_posix()])
            require(digest(stored)==digest(data),"Archivo publicado distinto: "+str(rel))
        print("Publicación verificada:",commit)
        print("https://github.com/ARivas3008/Disgaea-2-traducci-n-/tree/"+BRANCH+"/"+DEST.as_posix())
if __name__ == "__main__":
    main()
