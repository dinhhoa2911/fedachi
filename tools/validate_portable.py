"""Exercise the built .exe in temp profiles, without host Python/source paths."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

PROFILE_SCRIPT = r'''
import json,sys,zipfile
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
from pet_app.desktop.window import PetWindow
from pet_app.packages.library import Library,SAMPLE_PET
from pet_app.settings import Settings
app=QApplication([])
app.setOrganizationName('Itachi'); app.setApplicationName('DesktopPet')
app.setQuitOnLastWindowClosed(False)
root=Path(sys.argv[1]); mode=sys.argv[2]
library=Library(root/'library')
if mode=='seed':
    package=root/'test.petpack'
    data=json.loads((SAMPLE_PET/'manifest.json').read_text(encoding='utf-8'))
    data['id']='portable-persist'
    with zipfile.ZipFile(package,'w',compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('manifest.json',json.dumps(data))
        for image in SAMPLE_PET.rglob('*.png'):
            archive.write(image,image.relative_to(SAMPLE_PET).as_posix())
    library.import_package(package)
    package.unlink()
    Settings(size=240,automatic=False,selected_pet_id='portable-persist').save(root/'settings.json')
settings=Settings.load(root/'settings.json')
window=PetWindow(settings,root/'settings.json',library=library)
window.timer.stop()
assert window.active_pet_id=='portable-persist'
assert window.width()==240 and not window.behavior.automatic
assert window.player.using_png
window.show()
QTimer.singleShot(250,window.close)
assert app.exec()==0
'''


def snapshot(root):
    return {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*") if path.is_file()}


def validate(bundle, report_path):
    bundle = Path(bundle).resolve()
    if not (bundle / "FetiDachi.exe").is_file():
        raise FileNotFoundError("Build the portable folder first")
    result = {"version": json.loads((bundle / "build-info.json").read_text())["version"],
              "ok": False, "tests": {}, "physical_clean_machine_test": "not_available"}
    with tempfile.TemporaryDirectory(prefix="fetidachi-check-") as directory:
        temporary = Path(directory)
        # Use non-ASCII/spaces for both launcher and argument parsing.
        first = temporary / "Portable A"
        second = temporary / "Bản portable B"
        shutil.copytree(bundle, first)
        working = temporary / "Unrelated CWD"
        working.mkdir()
        env = dict(os.environ)
        env.update(PATH=os.environ.get("WINDIR", "C:/Windows")+"/System32",
                   PYTHONHOME="Z:/missing-python", PYTHONPATH="Z:/missing-source", QT_QPA_PLATFORM="offscreen")
        def execute(release, arguments, expected=0, native=False):
            local = dict(env)
            if native:
                local["QT_QPA_PLATFORM"] = "windows"
            process = subprocess.run([str(release / "FetiDachi.exe"), *map(str, arguments)],
                                     cwd=working, env=local, timeout=45)
            assert process.returncode == expected, (arguments, process.returncode)
        def profile(release, root, mode):
            local = dict(env)
            plugins = release / "runtime/Lib/site-packages/PySide6/plugins"
            local.update(QT_PLUGIN_PATH=str(plugins), QT_QPA_PLATFORM_PLUGIN_PATH=str(plugins / "platforms"))
            process = subprocess.run([str(release / "runtime/python.exe"), "-I", "-B", "-c", PROFILE_SCRIPT,
                                      str(root), mode], cwd=working, env=local, capture_output=True, text=True, timeout=30)
            assert process.returncode == 0, process.stderr[-2000:]
        owned_report = temporary / "kiểm tra runtime.json"
        execute(first, ["--self-test-report", owned_report])
        result["tests"]["self_check"] = json.loads(owned_report.read_text())
        assert result["tests"]["self_check"]["ok"]
        assert result["tests"]["self_check"]["runtime_paths_owned"]
        assert all(result["tests"]["self_check"]["native_dlls_owned"].values())
        existing = temporary / "existing profile"
        profile(first, existing, "seed")
        original = snapshot(existing)
        backup, backup_report = temporary / "profile.fetibak", temporary / "backup.json"
        execute(first, ["--profile-dir", existing, "--backup-to", backup, "--operation-report", backup_report])
        assert json.loads(backup_report.read_text())["ok"]
        assert snapshot(existing) == original
        restored, restore_report = temporary / "khôi phục", temporary / "restore.json"
        execute(first, ["--restore-from", backup, "--profile-dir", restored, "--operation-report", restore_report])
        assert json.loads(restore_report.read_text())["ok"]
        profile(first, restored, "check")
        result["tests"]["backup_restore_choice_settings_assets"] = True
        refuse = temporary / "refuse.json"
        execute(first, ["--restore-from", backup, "--profile-dir", existing, "--operation-report", refuse], expected=1)
        assert not json.loads(refuse.read_text())["ok"] and snapshot(existing) == original
        result["tests"]["existing_profile_not_overwritten"] = True
        shutil.copytree(bundle, second)
        before_relocation = snapshot(existing)
        profile(second, existing, "check")
        assert snapshot(existing) == before_relocation
        execute(second, ["--self-test-report", temporary / "relocated.json"])
        result["tests"]["replace_program_folder_same_profile"] = True
        # Native QPA smoke paints/exits a temporary pet; no UI input or real data.
        execute(second, ["--smoke-test"], native=True)
        result["tests"]["native_windows_platform_smoke"] = True
        execute(second, ["--smoke-test"])
        result["tests"]["host_python_path_disabled"] = True
        result["tests"]["unrelated_cwd_spaces_unicode"] = True
        result["tests"]["startup_modified"] = False
        result["ok"] = True
    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("Portable validation:", "PASS" if result["ok"] else "FAIL", report_path)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    validate(args.bundle, args.report)
