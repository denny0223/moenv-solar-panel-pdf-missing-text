"""Run inside the unmodified live GNOME desktop. Send metadata over the private serial port."""
import base64
import json
import os
from pathlib import Path
import pwd
import subprocess
import time


def out(*args):
    return subprocess.check_output(args, text=True).strip()


def main():
    print("PAGE27_GUEST_START", flush=True)
    until = time.monotonic() + 180
    while time.monotonic() < until:
        for pid in subprocess.run(["pgrep", "-x", "gnome-shell"], capture_output=True,
                                  text=True).stdout.split():
            try:
                proc = Path("/proc") / pid
                account = pwd.getpwuid(proc.stat().st_uid)
                if account.pw_name in ("root", "gdm"):
                    continue
                environ = dict(entry.split(b"=", 1) for entry in (proc/"environ").read_bytes().split(b"\0") if b"=" in entry)
                env = {os.fsdecode(k):os.fsdecode(v) for k,v in environ.items()}
                runtime = Path("/run/user") / str(account.pw_uid)
                if not (runtime / "bus").is_socket():
                    continue
                env.update(HOME=account.pw_dir, USER=account.pw_name, LOGNAME=account.pw_name,
                           XDG_RUNTIME_DIR=str(runtime), DBUS_SESSION_BUS_ADDRESS=f"unix:path={runtime}/bus")
                # Mutter may have created the Wayland socket after its own environment was set.
                sockets = [p.name for p in sorted(runtime.glob("wayland-*")) if p.is_socket()]
                props = out("loginctl", "show-user", account.pw_name, "-p", "Display", "--value")
                stype = out("loginctl", "show-session", props, "-p", "Type", "--value") if props else env.get("XDG_SESSION_TYPE", "")
                if stype == "wayland" and sockets:
                    env.update(WAYLAND_DISPLAY=sockets[0], GDK_BACKEND="wayland")
                elif stype == "x11" and "DISPLAY" in env:
                    env["GDK_BACKEND"] = "x11"
                else:
                    continue
                break
            except (FileNotFoundError, ProcessLookupError, subprocess.SubprocessError):
                continue
        else:
            time.sleep(2)
            continue
        break
    else:
        raise RuntimeError("No logged-in GNOME desktop found")
    env["PATH"] = "/usr/local/bin:/usr/bin:/bin"
    def as_user(cmd, **kwargs):
        return subprocess.Popen(cmd, user=account.pw_uid, group=account.pw_gid,
                                extra_groups=os.getgrouplist(account.pw_name, account.pw_gid),
                                cwd=account.pw_dir, env=env, **kwargs)
    for cmd in [["gsettings", "set", "org.gnome.desktop.session", "idle-delay", "0"],
                ["gsettings", "set", "org.gnome.desktop.screensaver", "lock-enabled", "false"]]:
        as_user(cmd).wait()
    pdf = Path(__file__).resolve().parent / "source.pdf"
    packages = {}
    for name in ("evince", "libpoppler-glib8", "libcairo2", "libfreetype6", "gnome-shell", "mutter-common"):
        packages[name] = out("dpkg-query", "-W", "-f=${Version}", name)
    meta = dict(os=out("lsb_release", "-ds"), kernel=out("uname", "-r"),
                session=stype, desktop=env.get("XDG_CURRENT_DESKTOP",""),
                gdk=env["GDK_BACKEND"], packages=packages,
                input_sha256=out("sha256sum", str(pdf)).split()[0])
    print("PAGE27_META " + base64.b64encode(json.dumps(meta).encode()).decode(), flush=True)
    log = open("/tmp/page27-evince.log", "w")
    as_user(["evince", "--presentation", "--page-index=27", str(pdf)], stdout=log, stderr=log)
    print("PAGE27_LAUNCHED", flush=True)


if __name__ == "__main__":
    main()
