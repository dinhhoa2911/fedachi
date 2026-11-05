"""Local Windows x64 onedir packager; no network, registry, startup or personal data.

Uses the installed CPython runtime, PySide6, and Microsoft's existing .NET C#
compiler. Walks PE import dependencies to collect only the Qt DLLs in use.
"""
import ctypes
import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def imports(path):
    data = Path(path).read_bytes()
    if data[:2] != b"MZ":
        return set()
    pe = struct.unpack_from("<I", data, 60)[0]
    if data[pe:pe+4] != b"PE\0\0":
        return set()
    count = struct.unpack_from("<H", data, pe+6)[0]
    size = struct.unpack_from("<H", data, pe+20)[0]
    optional = pe+24
    magic = struct.unpack_from("<H", data, optional)[0]
    directory = optional + (112 if magic == 0x20b else 96)
    image_base = struct.unpack_from("<Q" if magic == 0x20b else "<I", data, optional+(24 if magic == 0x20b else 28))[0]
    sections = [struct.unpack_from("<IIII", data, optional+size+i*40+8) for i in range(count)]
    def offset(rva):
        for virtual_size, address, raw_size, pointer in sections:
            if address <= rva < address + max(virtual_size, raw_size):
                return pointer+rva-address
        return rva
    def name(rva):
        begin = offset(rva)
        return data[begin:data.index(b"\0", begin)].decode("ascii").lower()
    result = set()
    for slot, record_size, name_index in ((1, 20, 3), (13, 32, 1)):
        rva, length = struct.unpack_from("<II", data, directory+slot*8)
        if not rva:
            continue
        position = offset(rva)
        for _ in range(max(1, length // record_size)):
            record = struct.unpack_from("<"+"I"*(record_size//4), data, position)
            if not any(record):
                break
            target = record[name_index]
            if slot == 13 and not record[0] & 1:
                target -= image_base
            result.add(name(target))
            position += record_size
    return result


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def build(destination=None):
    if sys.platform != "win32" or ctypes.sizeof(ctypes.c_void_p) != 8 or sys.version_info[:2] != (3, 11):
        raise RuntimeError("Build on Windows x64 / CPython 3.11 with this project's .venv.")
    import PySide6, shiboken6
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QImage
    from pet_app import __version__
    expected = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
    assert expected == __version__
    output = Path(destination).resolve() if destination else ROOT / "dist" / "FetiDachi"
    if output == (ROOT / "dist").resolve() or not output.is_relative_to((ROOT / "dist").resolve()):
        raise ValueError("Build output must be a child of this workspace's dist directory.")
    if output.exists():
        raise FileExistsError("dist/FetiDachi already exists; preserve/rename the previous build first.")
    output.mkdir(parents=True)
    runtime = output / "runtime"
    base = Path(sys.base_prefix)
    qt, shiboken = Path(PySide6.__file__).parent, Path(shiboken6.__file__).parent
    compiler = Path(os.environ.get("WINDIR", "C:/Windows")) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    if not compiler.is_file():
        raise RuntimeError("The existing .NET Framework x64 C# compiler is required; nothing is installed automatically.")
    for name in ("python.exe", "pythonw.exe", "python311.dll", "python3.dll"):
        copy(base / name, runtime / name)
    for path in (base / "DLLs").glob("*"):
        if path.suffix.lower() in (".pyd", ".dll") and not path.name.startswith("_tkinter"):
            copy(path, runtime / "DLLs" / path.name)
    for path in base.glob("vcruntime*.dll"):
        copy(path, runtime / path.name)
    copy(base / "LICENSE.txt", runtime / "LICENSE_PYTHON.txt")
    excluded = {"site-packages", "__pycache__", "test", "tests", "idlelib", "tkinter", "turtledemo", "ensurepip", "venv", "unittest"}
    with zipfile.ZipFile(runtime / "python311.zip", "w", compression=zipfile.ZIP_DEFLATED) as standard:
        for directory, dirs, names in os.walk(base / "Lib"):
            dirs[:] = [name for name in dirs if name not in excluded]
            for name in names:
                path = Path(directory) / name
                if path.suffix == ".py":
                    standard.write(path, path.relative_to(base / "Lib").as_posix())
    (runtime / "python311._pth").write_text("python311.zip\n.\nDLLs\nLib/site-packages\n../app\nimport site\n", encoding="utf-8")
    site = runtime / "Lib/site-packages"
    for package in (qt, shiboken):
        for directory, dirs, names in os.walk(package):
            dirs[:] = [name for name in dirs if name in {"support", "lib", "signature", "typing", "mapping"}]
            for name in names:
                path = Path(directory) / name
                if path.suffix == ".py":
                    copy(path, site / package.name / path.relative_to(package))
    # QtTest supports the shipped native regression tool; it is not loaded by the app.
    seeds = [qt / (name+".pyd") for name in ("QtCore", "QtGui", "QtWidgets", "QtTest")]
    seeds.extend(shiboken.glob("*.pyd"))
    for folder in ("platforms", "imageformats", "styles"):
        seeds.extend((qt / "plugins" / folder).glob("*.dll"))
    candidates = {}
    for folder in (base, base / "DLLs", qt, shiboken):
        for path in folder.glob("*.dll"):
            candidates[path.name.lower()] = path
    for pattern in ("vcruntime*.dll", "msvcp140*.dll", "concrt140.dll"):
        for path in (Path(os.environ.get("WINDIR", "C:/Windows")) / "System32").glob(pattern):
            candidates.setdefault(path.name.lower(), path)
    queued, seen = list(seeds), set()
    while queued:
        path = queued.pop()
        if path in seen:
            continue
        seen.add(path)
        if path.is_relative_to(qt):
            target = site / "PySide6" / path.relative_to(qt)
        elif path.is_relative_to(shiboken):
            target = site / "shiboken6" / path.relative_to(shiboken)
        else:
            target = runtime / path.name
        copy(path, target)
        queued.extend(candidates[name] for name in imports(path) if name in candidates)
    # Every MSVC runtime available with CPython/PySide is local to the bundle.
    for name, path in candidates.items():
        if name.startswith(("vcruntime", "msvcp140", "concrt140")):
            copy(path, runtime / path.name)
    for distribution in ("PySide6", "PySide6_Essentials", "PySide6_Addons", "shiboken6"):
        metadata = importlib.metadata.distribution(distribution)
        for item in metadata.files or []:
            if ".dist-info/" in str(item) and ("license" in str(item).lower() or item.name in ("METADATA", "WHEEL")):
                copy(metadata.locate_file(item), site / item)
    (runtime / "qt.conf").write_text("[Paths]\nPrefix=Lib/site-packages/PySide6\nPlugins=plugins\n", encoding="utf-8")
    # Exclude all personal .petpack files and developer environments.
    shutil.copytree(ROOT / "src/pet_app", output / "app/pet_app", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    copy(ROOT / "packaging/run_app.py", output / "app/run_app.py")
    copy(ROOT / "tools/check_native_render.py", output / "diagnostics/check_native_render.py")
    icon = ROOT / "src/pet_app/assets/app.ico"
    image = QImage(str(ROOT / "src/pet_app/assets/sample-cat/preview.png"))
    assert image.scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation).save(str(icon), "ICO")
    copy(icon, output / "app/pet_app/assets/app.ico")
    build_meta = ROOT / "build" / output.name
    build_meta.mkdir(parents=True, exist_ok=True)
    assembly = build_meta / "AssemblyInfo.cs"
    assembly.write_text('using System.Reflection;\n[assembly: AssemblyVersion("'+__version__+'.0")]\n', encoding="utf-8")
    command = [str(compiler), "/nologo", "/target:winexe", "/optimize+", "/reference:System.Windows.Forms.dll",
               "/out:"+str(output / "FetiDachi.exe"), "/win32icon:"+str(icon), str(ROOT / "packaging/Launcher.cs"), str(assembly)]
    subprocess.run(command, check=True, cwd=ROOT)
    metadata = {"version": __version__, "python": sys.version.split()[0], "pyside6": PySide6.__version__,
                "architecture": "windows-x64", "layout": "onedir-local-cpython", "identity": "Itachi/DesktopPet",
                "launcher_sha256": hashlib.sha256((output / "FetiDachi.exe").read_bytes()).hexdigest()}
    (output / "build-info.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    copy(ROOT / "packaging/CACH-CHAY.txt", output / "CACH-CHAY.txt")
    checksums = []
    for path in sorted(output.rglob("*")):
        if path.is_file():
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            checksums.append(f"{digest}  {path.relative_to(output).as_posix()}")
    (output / "SHA256SUMS.txt").write_text("\n".join(checksums)+"\n", encoding="utf-8")
    print("Built", output)
    print("DLLs resolved:", len(seen), "total bytes:", sum(p.stat().st_size for p in output.rglob("*") if p.is_file()))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    build(parser.parse_args().output)
