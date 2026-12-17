#!/usr/bin/env python3
"""Download and verify the PE2DD remastered mod for this checkout."""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
CHD_NAMES = (
    "Parasite Eve II (USA) (Disc 1).chd",
    "Parasite Eve II (USA) (Disc 2).chd",
)
CHUNK = 1024 * 1024


def sha256(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def local_path(name):
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or "\\" in name:
        raise ValueError(f"Ruta inválida: {name}")
    path = ROOT.joinpath(*relative.parts)
    if not path.resolve().is_relative_to(ROOT):
        raise ValueError(f"Ruta fuera de PE2DD: {name}")
    return path


def load_manifests():
    expected = {}
    for line in (ROOT / "mod-assets.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ", 1)
        if name in expected or not name.startswith("datos/mods/pe2dd/"):
            raise ValueError(f"Entrada inválida en el manifiesto: {name}")
        local_path(name)
        expected[name] = digest
    release = json.loads((ROOT / "release-assets.json").read_text(encoding="utf-8"))
    names = [name for package in release["packages"] for name in package["files"]]
    if len(names) != len(set(names)) or set(names) != set(expected):
        raise ValueError("Los manifiestos de recursos y paquetes no coinciden.")
    return expected, release


def check_files(expected):
    missing, conflicts = set(), []
    for name, digest in expected.items():
        target = local_path(name)
        if target.is_symlink() or (target.exists() and not target.is_file()):
            conflicts.append(name)
        elif not target.exists():
            missing.add(name)
        elif sha256(target) != digest:
            conflicts.append(name)
    if conflicts:
        details = "\n".join(conflicts[:15])
        raise ValueError(
            f"{len(conflicts)} archivos locales difieren del manifiesto. "
            f"Se conservaron; respáldalos o muévelos antes de reintentar.\n{details}"
        )
    return missing


def copy_verified(source, target, expected):
    """Write only a new file, after checking the source contents."""
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".pe2dd-", delete=False) as output:
            temporary = Path(output.name)
            digest = hashlib.sha256()
            while chunk := source.read(CHUNK):
                digest.update(chunk)
                output.write(chunk)
        if digest.hexdigest() != expected:
            raise ValueError(f"SHA-256 incorrecto: {target}")
        try:
            # Atomic publication without replacing an existing file.
            os.link(temporary, target)
        except FileExistsError:
            if not target.is_file() or target.is_symlink() or sha256(target) != expected:
                raise ValueError(f"El archivo local cambió durante la instalación: {target}")
        except OSError:
            # Some removable drives do not support hard links.
            try:
                with target.open("xb") as output, temporary.open("rb") as verified:
                    try:
                        shutil.copyfileobj(verified, output, CHUNK)
                    except BaseException:
                        output.close()
                        target.unlink()
                        raise
            except FileExistsError:
                if not target.is_file() or target.is_symlink() or sha256(target) != expected:
                    raise ValueError(f"El archivo local cambió durante la instalación: {target}")
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def verify_archive(path, package):
    if path.stat().st_size != package["size"] or sha256(path) != package["sha256"]:
        raise ValueError(f"Paquete dañado o incompleto: {path.name}")


def download_package(package, release, directory):
    name = package["name"]
    if Path(name).name != name:
        raise ValueError(f"Nombre de paquete inválido: {name}")
    url = (
        f"https://github.com/{release['repository']}/releases/download/"
        f"{release['tag']}/{name}"
    )
    destination = directory / name
    for attempt in range(1, 4):
        try:
            print(f"Descargando {name} ({package['size'] / 1024**2:.0f} MiB)...", flush=True)
            request = urllib.request.Request(url, headers={"User-Agent": "PE2DD-installer"})
            with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as output:
                shutil.copyfileobj(response, output, CHUNK)
            verify_archive(destination, package)
            return destination
        except (OSError, ValueError) as error:
            destination.unlink(missing_ok=True)
            if attempt == 3:
                raise
            print(f"Intento {attempt} fallido: {error}; reintentando.", file=sys.stderr)
            time.sleep(attempt * 2)


def extract_package(path, package, expected, missing):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(package["files"]):
            raise ValueError(f"Contenido inesperado en {path.name}")
        for name in names:
            if name in missing:
                with archive.open(name) as source:
                    copy_verified(source, local_path(name), expected[name])
                missing.remove(name)


def install_discs(source_dir):
    disc_dir = ROOT / "discos"
    if source_dir is not None:
        for name in CHD_NAMES:
            source = source_dir / name
            if not source.is_file():
                raise ValueError(f"No se encontró el disco original: {source}")
            target = local_path(f"discos/{name}")
            if source.resolve() == target.resolve():
                continue
            digest = sha256(source)
            if target.exists():
                if not target.is_file() or target.is_symlink() or sha256(target) != digest:
                    raise ValueError(f"Ya existe un disco local diferente: {target}")
            else:
                print(f"Copiando {name}...", flush=True)
                with source.open("rb") as original:
                    copy_verified(original, target, digest)
    missing = [name for name in CHD_NAMES if not (disc_dir / name).is_file()]
    if missing:
        print("Recursos instalados. Para jugar, coloca tus CHD USA originales en discos/:")
        for name in missing:
            print(f"  {name}")
    else:
        print("Los dos discos CHD están disponibles.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets-dir", type=Path, help="Instalar desde los ZIP ya descargados, sin red.")
    parser.add_argument("--discs", type=Path, help="Copiar los CHD originales desde esta carpeta.")
    parser.add_argument("--verify-only", action="store_true", help="Verificar los recursos sin escribir.")
    args = parser.parse_args()
    expected, release = load_manifests()
    print(f"Verificando {len(expected)} recursos...", flush=True)
    missing = check_files(expected)
    if args.verify_only:
        if missing:
            raise ValueError(f"Faltan {len(missing)} recursos.")
        print(f"OK: {len(expected)} recursos coinciden con SHA-256.")
        return
    # Obtain and validate only the packages which contain missing files.
    with tempfile.TemporaryDirectory(prefix="pe2dd-assets-") as temporary:
        for package in release["packages"]:
            if missing.isdisjoint(package["files"]):
                continue
            if args.assets_dir is not None:
                path = args.assets_dir / package["name"]
                print(f"Verificando {path.name}...", flush=True)
                verify_archive(path, package)
            else:
                path = download_package(package, release, Path(temporary))
            extract_package(path, package, expected, missing)
            if args.assets_dir is None:
                path.unlink()
    if missing:
        raise ValueError(f"Faltan {len(missing)} recursos después de instalar.")
    print(f"OK: {len(expected)} recursos verificados.")
    install_discs(args.discs)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
