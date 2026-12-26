#!/usr/bin/env python3
"""Check and install official Neo Geo Launcher release packages."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import shutil
import ssl
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener
import zipfile


REPOSITORY = "vornoff/neogeo-launcher"
LATEST_RELEASE = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
MAX_PACKAGE = 256 * 1024 * 1024
WINDOWS = sys.platform == "win32"
MACOS = sys.platform == "darwin"
EXE = "neogeo-launcher.exe"
PACKAGE_DIRS = {"fonts", "licenses", "python", "shaders", "src", "tcc", "third_party", "tools"}
PACKAGE_FILES = {EXE, "m68krecomp.exe", "SDL2.dll", "SDL3.dll", "librashader.dll",
                 "README.md", "MANUAL.md", "README.txt"}
APP = "Neo Geo Launcher.app"        # name in the package; an installed application may have another one
APP_ID = "io.github.vornoff.neogeo-launcher"
APP_EXE = Path("Contents/MacOS/neogeo-launcher")
MACOS_CERTIFICATES = "/etc/ssl/cert.pem"
WINDOWS_DEVICES = {"CON", "PRN", "AUX", "NUL"} | {f"{kind}{i}" for kind in ("COM", "LPT") for i in range(10)}
GITHUB_HOSTS = {"api.github.com", "github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"}


def version_number(version):
    if not re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,6}){1,2}", version):
        raise ValueError("Invalid release version")
    parts = tuple(map(int, version.split(".")))
    return parts + (0,) * (3 - len(parts))


class GitHubRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        destination = urlsplit(newurl)
        if destination.scheme != "https" or destination.hostname not in GITHUB_HOSTS:
            raise ValueError("GitHub redirected outside the allowed HTTPS hosts")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def https_context():
    """macOS only"""
    context = ssl.create_default_context()
    if not context.cert_store_stats()["x509_ca"] and os.path.isfile(MACOS_CERTIFICATES):
        context.load_verify_locations(MACOS_CERTIFICATES)   # python.org's Python comes without certificates
    return context


def fetch(url, accept):
    handlers = [HTTPSHandler(context=https_context())] if MACOS else []
    return build_opener(GitHubRedirects(), *handlers).open(
        Request(url, headers={"Accept": accept, "User-Agent": "NeoGeoLauncher"}), timeout=15)


def latest_release(current):
    with fetch(LATEST_RELEASE, "application/vnd.github+json") as response:
        payload = response.read(1024 * 1024 + 1)
    if len(payload) > 1024 * 1024:
        raise ValueError("GitHub release metadata is too large")
    release = json.loads(payload)
    tag = release["tag_name"]
    if not tag.startswith("v") or release["draft"] or release["prerelease"]:
        raise ValueError("GitHub did not return a stable release")
    version = tag[1:]
    if version_number(version) <= version_number(current):
        return None
    suffix = "windows-x64.zip" if WINDOWS else f"macos-{platform.machine()}.zip" if MACOS else "x86_64.AppImage"
    name = f"NeoGeoLauncher-{version}-{suffix}"
    matches = [asset for asset in release["assets"] if asset["name"] == name]
    if MACOS and not matches:       # built separately, can follow later than the other packages
        raise ValueError(f"Version {version} has no macOS package yet")
    if len(matches) != 1:
        raise ValueError("The release package for this platform is missing")
    asset = matches[0]
    digest = asset.get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest) or not 0 < asset["size"] <= MAX_PACKAGE:
        raise ValueError("The release has no valid package checksum or size")
    return version, f"https://github.com/{REPOSITORY}/releases/download/{tag}/{name}", asset["size"], digest[7:]


def download(url, size, expected_hash, destination):
    digest = hashlib.sha256()
    remaining = size
    deadline = time.monotonic() + 180
    with fetch(url, "application/octet-stream") as response, destination.open("wb") as file:
        while chunk := response.read(256 * 1024):
            remaining -= len(chunk)
            if remaining < 0:
                raise ValueError("The download exceeds its stated size")
            if time.monotonic() > deadline:
                raise TimeoutError("The download took too long")
            digest.update(chunk)
            file.write(chunk)
    if remaining or digest.hexdigest() != expected_hash:
        raise ValueError("The download size or SHA-256 checksum does not match GitHub")


def unpack_windows(package, destination):
    files = []
    seen = set()
    total = 0
    with zipfile.ZipFile(package) as archive:
        for entry in archive.infolist():
            parts = entry.filename.rstrip("/").split("/")
            if parts[0] != "NeoGeoLauncher" or any(
                not part or part in {".", ".."} or part.endswith((".", " "))
                or any(c in part for c in '\\:<>"|?*\x00')
                or part.split(".", 1)[0].upper() in WINDOWS_DEVICES
                for part in parts
            ) or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError("The release archive contains an unsafe path")
            if entry.is_dir():
                continue
            relative = Path(*parts[1:])
            if not relative.parts or (len(relative.parts) == 1 and relative.name not in PACKAGE_FILES) or (
                len(relative.parts) > 1 and relative.parts[0] not in PACKAGE_DIRS
            ):
                raise ValueError("The release archive contains an unexpected file")
            total += entry.file_size
            key = relative.as_posix().casefold()
            if key in seen or total > MAX_PACKAGE:
                raise ValueError("The release archive is too large or has duplicate files")
            seen.add(key)
            output = destination / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as source, output.open("xb") as target:
                shutil.copyfileobj(source, target)
            files.append(relative)
    if Path(EXE) not in files:
        raise ValueError("The release archive does not contain the launcher")
    return files


def unpack_macos(package, destination, version):
    """Unpack the application bundle, then check its identity, version and code signature."""
    seen = set()
    total = 0
    with zipfile.ZipFile(package) as archive:
        for entry in archive.infolist():
            parts = entry.filename.rstrip("/").split("/")
            kind = stat.S_IFMT(entry.external_attr >> 16)
            if parts[0] != APP or any(
                not part or part in {".", ".."} or any(c in part for c in "\\:\x00") for part in parts
            ) or kind not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ValueError("The release archive contains an unsafe path")
            if len(parts) > 1 and parts[1] != "Contents":
                raise ValueError("The release archive contains an unexpected file")
            output = destination.joinpath(*parts)
            if entry.is_dir():
                output.mkdir(parents=True, exist_ok=True)
                continue
            total += entry.file_size
            key = "/".join(parts).casefold()
            if key in seen or total > MAX_PACKAGE:
                raise ValueError("The release archive is too large or has duplicate files")
            seen.add(key)
            output.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as source, output.open("xb") as target:
                shutil.copyfileobj(source, target)
            output.chmod(0o755 if entry.external_attr >> 16 & 0o100 else 0o644)
    bundle = destination / APP
    if not (bundle / APP_EXE).is_file() or not (bundle / "Contents/Info.plist").is_file():
        raise ValueError("The release archive does not contain the launcher")
    with (bundle / "Contents/Info.plist").open("rb") as file:
        info = plistlib.load(file)
    if info.get("CFBundleIdentifier") != APP_ID or info.get("CFBundleShortVersionString") != version:
        raise ValueError("The release archive contains another application or version")
    if run_quiet(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(bundle)]) != 0:
        raise ValueError("The code signature of the new application is damaged")
    return bundle


def run_quiet(argv):
    return subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, timeout=120).returncode


def fingerprint(path):
    info = path.stat()
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns]


def check_target(path):
    if WINDOWS:
        name = path.name.lower()
        versioned = re.fullmatch(r"neogeolauncher-[0-9]{1,6}(?:\.[0-9]{1,6}){1,2}\.exe", name)
        if (name != EXE and not versioned) or not (path.parent / "python" / "python.exe").is_file():
            raise ValueError("This is not a portable Windows installation")
    elif MACOS:
        bundle = path.parents[2]
        if bundle.suffix != ".app" or bundle / APP_EXE != path:
            raise ValueError("This is not the macOS application")
        # macOS runs a downloaded application that was never moved from a hidden read-only copy.
        if "AppTranslocation" in path.parts:
            raise ValueError("Move Neo Geo Launcher to the Applications folder, then open it again")
    else:
        with path.open("rb") as file:
            header = file.read(11)
        if header[:4] != b"\x7fELF" or header[8:11] != b"AI\x02":
            raise ValueError("This is not an AppImage")


@contextmanager
def install_lock(path):
    with path.open("a+b") as lock:
        if WINDOWS:
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def wait_for_launcher(pid):
    if WINDOWS:
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel.OpenProcess.restype = wintypes.HANDLE
        kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel.OpenProcess(0x00100000, False, pid)  # SYNCHRONIZE
        if handle:
            try:
                if kernel.WaitForSingleObject(handle, 120_000) != 0:
                    raise TimeoutError("The launcher is still running")
            finally:
                kernel.CloseHandle(handle)
        elif ctypes.get_last_error() != 87:  # ERROR_INVALID_PARAMETER: process already exited
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        deadline = time.monotonic() + 120
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(0.1)
        raise TimeoutError("The launcher is still running")


def start_application(bundle):
    if run_quiet(["/usr/bin/open", "-n", str(bundle)]) != 0:
        raise OSError("macOS could not open the application")


def start_launcher(path):
    if MACOS:
        start_application(path.parents[2])
        return
    env = os.environ.copy()
    for key in ("APPIMAGE", "APPDIR", "ARGV0"):
        env.pop(key, None)
    spawn([str(path)], cwd=path.parent, env=env)


def restart_updated_launcher(target, version):
    name = f"NeoGeoLauncher-{version}.exe" if WINDOWS else f"NeoGeoLauncher-{version}-x86_64.AppImage"
    # The macOS application keeps its name, so that the Dock and aliases still find it.
    destination = target if MACOS else target.with_name(name)
    if not WINDOWS and any(
        os.path.lexists(str(path) + suffix)
        for path in (target, destination) for suffix in (".home", ".config")
    ):
        # AppImage portable folders must keep matching the launcher filename.
        destination = target
    if destination == target:
        start_launcher(target)
        return
    if WINDOWS:
        # Windows locks the executable on launch. Move it first without replacing
        # an existing destination, and restore the old name if launching fails.
        try:
            target.rename(destination)
        except OSError:
            start_launcher(target)
            return
        try:
            start_launcher(destination)
        except OSError:
            destination.rename(target)
            raise
        return
    try:
        # A hard link reserves the new name without overwriting anything and keeps the old
        # name available for rollback until the new launcher has started.
        os.link(target, destination)
    except OSError:
        start_launcher(target)
        return
    try:
        start_launcher(destination)
    except OSError:
        destination.unlink()
        raise
    try:
        target.unlink()
    except OSError:
        pass  # Both names point at the updated launcher if the old name cannot be removed.


def spawn(argv, **kwargs):
    detached = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {
        "start_new_session": True
    }
    return subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, **detached, **kwargs)


def safe_destination(root, relative):
    current = root
    for part in relative.parts:
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"Package destination is a link: {relative}")
    return current


def replace_package(stage, target, files, restart):
    """Move staged files into place and roll back every completed move on error."""
    backup = stage / "backup"
    replaced = []
    for relative in files:
        old = safe_destination(target.parent, relative)
        if old.exists():
            if not old.is_file():
                raise ValueError(f"Package destination is not a file: {relative}")
            copy = backup / relative
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(old, copy)
    try:
        # Keep the original launcher available until the rest of the package is installed.
        files.sort(key=lambda name: name == Path(target.name))
        for relative in files:
            path = target.parent / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            os.replace(stage / "files" / relative, path)
            replaced.append(relative)
        restart()
    except Exception:
        try:
            for relative in reversed(replaced):
                path = target.parent / relative
                old = backup / relative
                if old.exists():
                    os.replace(old, path)
                else:
                    path.unlink()
        except OSError as exc:
            raise RuntimeError(f"Update rollback failed. Original files are in {backup}: {exc}") from exc
        raise


def replace_application(stage, bundle, restart):
    """Exchange the whole bundle and put the old one back on error."""
    old = stage / "old.app"
    failed = stage / "failed.app"
    try:
        bundle.rename(old)
    except PermissionError as exc:
        raise PermissionError("macOS did not allow replacing the application. Download the new version "
                              "and replace it by hand") from exc
    try:
        (stage / "files" / APP).rename(bundle)
        restart()
    except Exception:
        try:
            if bundle.exists():
                bundle.rename(failed)
            old.rename(bundle)
        except OSError as exc:
            raise RuntimeError(f"Update rollback failed. The original application is {old}: {exc}") from exc
        raise


def prepare(target, current, expected, pid, status):
    before = fingerprint(target)
    update = latest_release(current)
    if update is None or update[0] != expected:
        raise ValueError("The latest release changed. Check for updates again.")
    version, url, size, digest = update
    folder = target.parents[3] if MACOS else target.parent       # beside the application bundle
    if not os.access(folder, os.W_OK):
        raise ValueError(f"No permission to change the folder {folder}")
    for previous in folder.glob(".ngl-update-*"):
        if (previous / "finished").is_file() and not previous.is_symlink():
            shutil.rmtree(previous, ignore_errors=True)
    stage = Path(tempfile.mkdtemp(prefix=".ngl-update-", dir=folder))
    try:
        package = stage / "package"
        download(url, size, digest, package)
        files = stage / "files"
        if WINDOWS:
            entries = unpack_windows(package, files)
            if target.name.lower() != EXE:
                (files / EXE).rename(files / target.name)
                entries[entries.index(Path(EXE))] = Path(target.name)
            package.unlink()
            runner = stage / "runner"
            shutil.copytree(target.parent / "python", runner)
            python = runner / "python.exe"
        elif MACOS:
            unpack_macos(package, files, version)
            package.unlink()
            entries = []
            python = Path(sys.executable)
        else:
            check_target(package)
            files.mkdir()
            entries = [Path(target.name)]
            package.chmod(stat.S_IMODE(target.stat().st_mode))
            package.replace(files / target.name)
            python = Path(sys.executable)
        script = stage / "update_launcher.py"
        shutil.copyfile(__file__, script)
        (stage / "install.json").write_text(json.dumps({
            "version": version, "target": str(target), "before": before, "pid": pid,
            "status": str(status), "files": [p.as_posix() for p in entries],
        }), encoding="utf-8")
        spawn([str(python), "-I", str(script), "apply", str(stage)], cwd=stage)
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    print("STAGED")


def apply(stage):
    plan = json.loads((stage / "install.json").read_text(encoding="utf-8"))
    target = Path(plan["target"])
    status = Path(plan["status"])
    restart_old = False
    try:
        wait_for_launcher(plan["pid"])
        # The lock must not lie inside the macOS bundle, which is replaced as a whole.
        with install_lock((status.parent if MACOS else target.parent) / ".ngl-update.lock"):
            if fingerprint(target) != plan["before"]:
                raise ValueError("The installation changed while the package was downloading")
            restart_old = True

            def restart():
                status.write_text(f"INSTALLED {plan['version']}\n", encoding="utf-8")
                restart_updated_launcher(target, plan["version"])

            if MACOS:
                replace_application(stage, target.parents[2], restart)
            else:
                replace_package(stage, target, [Path(p) for p in plan["files"]], restart)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        status.write_text(f"ERROR {exc}\n", encoding="utf-8")
        if restart_old and not isinstance(exc, RuntimeError):
            start_launcher(target)
        if isinstance(exc, RuntimeError):
            return 1                 # keep recovery copies if rollback failed
    if WINDOWS:
        (stage / "finished").touch()    # a running Windows helper cannot remove its own Python executable
    shutil.rmtree(stage, ignore_errors=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_subparsers(dest="action", required=True)
    check = action.add_parser("check")
    install = action.add_parser("prepare")
    for command in (check, install):
        command.add_argument("target", type=Path)
        command.add_argument("current")
    install.add_argument("expected")
    install.add_argument("pid", type=int)
    install.add_argument("status", type=Path)
    action.add_parser("apply").add_argument("stage", type=Path)
    args = parser.parse_args()
    if args.action == "apply":
        return apply(args.stage)
    try:
        target = args.target.resolve(strict=True)
        check_target(target)
        if args.action == "check":
            update = latest_release(args.current)
            print(f"AVAILABLE {update[0]}" if update else "CURRENT")
        else:
            prepare(target, args.current, args.expected, args.pid, args.status)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        print(f"ERROR {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
