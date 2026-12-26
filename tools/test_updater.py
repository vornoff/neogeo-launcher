#!/usr/bin/env python3
"""Tests the macOS part of tools/update_launcher.py with a simulated release, without network.

usage: tools/test_updater.py [<NeoGeoLauncher-<version>-macos-<cpu>.zip>]

On macOS the package is required: a copy of the application is really replaced, its signature is checked and it
is started with "open". Elsewhere codesign and open are simulated; without a package a small stand-in is used.
"""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import time
import zipfile

REAL = sys.platform == "darwin"
SOURCE = Path(__file__).resolve().parent / "update_launcher.py"
spec = importlib.util.spec_from_file_location("update_launcher", SOURCE)
updater = importlib.util.module_from_spec(spec)
sys.dont_write_bytecode = True
spec.loader.exec_module(updater)
updater.MACOS = True

EXE = updater.APP_EXE
opened = []
signature = 0
start = 0


def simulated(argv):
    if argv[0].endswith("codesign"):
        return signature
    opened.append(argv[-1])
    return start


def stand_in(version, **extra):
    data = io.BytesIO()
    files = {
        "Contents/Info.plist": plistlib.dumps({"CFBundleIdentifier": updater.APP_ID,
                                               "CFBundleShortVersionString": version}),
        str(EXE): b"program " + version.encode(), "Contents/Resources/README.md": b"new",
    }
    with zipfile.ZipFile(data, "w") as archive:
        for name, content in files.items():
            entry = zipfile.ZipInfo(f"{updater.APP}/{name}")
            entry.external_attr = (0o100755 if name == str(EXE) else 0o100644) << 16
            archive.writestr(entry, content)
        for name, mode in extra.get("more", ()):
            entry = zipfile.ZipInfo(name)
            entry.external_attr = mode << 16
            archive.writestr(entry, b"/tmp")
    return data.getvalue()


def installed(root, package, name="My Launcher.app"):
    """an installation with a changed bundle name and a file that only the old version has"""
    files = root / "unpacked"
    files.mkdir(parents=True)
    zipped = root / "old.zip"
    zipped.write_bytes(package)
    with zipfile.ZipFile(zipped) as archive:
        for entry in archive.infolist():
            path = Path(archive.extract(entry, files))
            if path.is_file():
                path.chmod(entry.external_attr >> 16 & 0o777)
    zipped.unlink()
    bundle = root / name
    (files / updater.APP).rename(bundle)
    files.rmdir()
    (bundle / "Contents/Resources/old-version").write_text("old")
    return bundle


def release(package, version):
    updater.latest_release = lambda current: (version, "unused", len(package), hashlib.sha256(package).hexdigest())
    updater.fetch = lambda url, accept: io.BytesIO(package)


def prepare(bundle, version, status):
    """runs prepare; returns the stage and leaves "apply" to the caller"""
    calls = []
    spawn, updater.spawn = updater.spawn, lambda argv, **kw: calls.append(argv)
    previous = subprocess.Popen([sys.executable, "-c", ""])
    previous.wait()
    try:
        updater.check_target(bundle / EXE)
        updater.prepare(bundle / EXE, "0.1", version, previous.pid, status)
    finally:
        updater.spawn = spawn
    return calls[0]


def leftovers(root):
    return sorted(p.name for p in root.iterdir() if p.name.startswith(".ngl-update-"))


def fails(what, call, text):
    try:
        call()
    except (ValueError, OSError) as exc:
        assert text in str(exc), f"{what}: {exc}"
        print(f"ok   {what}")
        return
    raise AssertionError(f"{what}: accepted")


def test_simulated(root, package, version):
    global signature, start
    updater.run_quiet = simulated
    release(package, version)
    marker = "Contents/Resources/old-version"

    work = root / "good"
    bundle = installed(work, package)
    status = work / "status"
    stage = Path(prepare(bundle, version, status)[-1])
    assert updater.apply(stage) == 0
    assert status.read_text() == f"INSTALLED {version}\n" and opened == [str(bundle)]
    assert not (bundle / marker).exists() and (bundle / EXE).stat().st_mode & 0o111
    assert not leftovers(work)
    print("ok   the application is replaced, keeps its name and starts")

    work = root / "rollback"
    bundle = installed(work, package)
    status = work / "status"
    stage = Path(prepare(bundle, version, status)[-1])
    start = 1
    try:
        updater.apply(stage)
    except OSError:
        pass                        # the simulated "open" also refuses the old application
    start = 0
    assert (bundle / marker).exists() and status.read_text().startswith("ERROR ")
    print("ok   the old application returns if the new one does not start")

    work = root / "changed"
    bundle = installed(work, package)
    status = work / "status"
    stage = Path(prepare(bundle, version, status)[-1])
    (bundle / EXE).write_bytes(b"changed meanwhile")
    updater.apply(stage)
    assert (bundle / marker).exists() and "changed" in status.read_text()
    print("ok   an installation changed meanwhile stays untouched")

    work = root / "refused"
    bundle = installed(work, package)
    attempt = lambda: prepare(bundle, version, work / "status")
    signature = 1
    fails("a damaged signature is refused", attempt, "signature")
    signature = 0
    release(stand_in("9.8"), version)
    fails("another version is refused", attempt, "another application or version")
    app = updater.APP
    for what, name, mode in (("a path outside the bundle", f"{app}/../evil", 0o100644),
                             ("a second folder", "Other.app/Contents/x", 0o100644),
                             ("a symbolic link", f"{app}/Contents/link", 0o120777),
                             ("a file beside Contents", f"{app}/x", 0o100644)):
        release(stand_in(version, more=[(name, mode)]), version)
        fails(f"{what} is refused", attempt, "The release archive contains an un")
    assert (bundle / marker).exists() and not leftovers(work) and not (work / "evil").exists()

    hidden = work / "AppTranslocation/1/d/Neo Geo Launcher.app"
    fails("a translocated application is refused", lambda: updater.check_target(hidden / EXE), "Applications folder")
    fails("a program outside a bundle is refused", lambda: updater.check_target(work / "a/b/c/neogeo-launcher"),
          "not the macOS application")


def test_real(root, package, version):
    """the helper runs as its own process, as started by the launcher"""
    release(package, version)
    bundle = installed(root, package)
    status = root / "status"
    argv = prepare(bundle, version, status)
    plan = json.loads((Path(argv[-1]) / "install.json").read_text())
    assert plan["target"] == str(bundle / EXE)
    subprocess.run(argv, check=True, timeout=180)
    assert status.read_text() == f"INSTALLED {version}\n", status.read_text()
    assert not (bundle / "Contents/Resources/old-version").exists()
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(bundle)], check=True)
    for _ in range(60):
        found = subprocess.run(["/usr/bin/pgrep", "-f", str(bundle / EXE)], capture_output=True, text=True).stdout.split()
        if found:
            break
        time.sleep(0.5)
    assert found, "the updated application is not running"
    time.sleep(3)
    for pid in found:
        subprocess.run(["/bin/kill", pid], check=True)      # fails if it ended by itself
    print("ok   the real application is replaced, its signature is valid and it runs")


def main():
    if REAL and len(sys.argv) < 2:
        sys.exit("usage: test_updater.py <macOS package>")
    package, version = stand_in("0.2"), "0.2"
    with tempfile.TemporaryDirectory(prefix="ngl-updater-") as work:
        root = Path(work).resolve()
        if len(sys.argv) > 1:
            real = Path(sys.argv[1])
            run = updater.run_quiet
            if REAL:
                (root / "real").mkdir()
                test_real(root / "real", real.read_bytes(), real.name.split("-")[1])
            else:
                updater.run_quiet = simulated
                updater.unpack_macos(real, root / "unpacked", real.name.split("-")[1])
                print("ok   the package is unpacked")
            updater.run_quiet = run
        test_simulated(root, package, version)
    print("all updater tests passed")


if __name__ == "__main__":
    main()
