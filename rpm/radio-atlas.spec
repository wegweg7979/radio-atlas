# radio-atlas.spec — live radio on a rotatable globe, as its own window.
#
# radio-atlas (https://github.com/wegweg7979/radio-atlas, MIT) is a fork of the
# Omarchy plugin of the same name, changed from a bar item into a standalone
# Quickshell application. There is nothing to compile: the package installs the
# QML, the helper scripts and a launcher, and Quickshell renders the window.
#
# The app draws itself with the running Omarchy shell's UI kit (qs.Ui and
# qs.Commons), which Quickshell resolves against the config root. /usr is
# read-only at runtime, so the two module links are created here, at install
# time, pointing at the shell omedora ships.

%global debug_package %{nil}

Name:           radio-atlas
Version:        0.3.0
Release:        1%{?dist}
Summary:        Live radio on a rotatable globe, as a standalone window

License:        MIT
URL:            https://github.com/wegweg7979/radio-atlas

# GitHub's tag archive unpacks to radio-atlas-<version>/. bin/spec-sources
# fetches it and rewrites radio-atlas.spec.sources with its sha256 — a step of
# its own, because the hash cannot exist before the tag does.
Source0:        %{url}/archive/refs/tags/v%{version}/%{name}-%{version}.tar.gz

# Pure QML and shell scripts.
BuildArch:      noarch

BuildRequires:  desktop-file-utils

# The window is a Quickshell config, not a Qt binary.
Requires:       quickshell
# Playback runs in mpv over its IPC socket; radio-mpris publishes the media
# controls through python-dbus, and the stream proxy is python-gobject-free
# stdlib — but the sandbox and the fetch helpers are these:
Requires:       mpv
Requires:       jq
Requires:       curl
Requires:       bubblewrap
Requires:       iproute
Requires:       socat
Requires:       python3-dbus
Requires:       python3-gobject
Requires:       wl-clipboard
Requires:       util-linux
Requires:       coreutils
Requires:       bash
# qs.Ui and qs.Commons come from the shell the desktop ships (symlinked below);
# without omedora the app has no UI kit to draw with.
Requires:       omedora

%description
radio-atlas explores live radio stations on a rotatable globe and plays them
through mpv, with an MPRIS bridge so the desktop's media widget can pause, skip
and stop.

It is a fork of the Omarchy plugin akshar.radio-atlas: the globe, the player,
the country/station data and the sandboxed network proxy are the plugin's work;
what changed is that the window belongs to the app. It is launched like any
other app, Hyprland tiles it, and closing it exits the process.

%prep
%autosetup -n %{name}-%{version}

%build
# Nothing to compile.

%install
appdir=%{buildroot}%{_datadir}/%{name}
install -d "$appdir/bin" "$appdir/assets"

install -m 0644 shell.qml RadioAtlas.qml Globe.qml SearchField.qml \
  RadioProcess.qml RadioModel.js app.json "$appdir"/
install -m 0644 assets/countries.json assets/country-search.json \
  assets/NOTICE.md assets/radio-atlas.svg "$appdir/assets/"

for helper in radio-clipboard radio-favicon radio-fetch radio-mpris radio-player \
    radio-proxy radio-sandbox radio-session radio-state radio-run radio-status.lua; do
  install -m 0755 "$helper" "$appdir/"
done
install -m 0755 bin/radio-atlas "$appdir/bin/radio-atlas"

# Read-only /usr: the qs.* module links are baked in here rather than made at
# launch time.
ln -s %{_datadir}/omarchy/shell/Ui "$appdir/Ui"
ln -s %{_datadir}/omarchy/shell/Commons "$appdir/Commons"

# The launcher resolves its own directory, so the command is a one-line door to
# the installed tree.
install -d %{buildroot}%{_bindir}
cat > %{buildroot}%{_bindir}/radio-atlas <<'EOF'
#!/bin/sh
exec /usr/share/radio-atlas/bin/radio-atlas "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/radio-atlas

install -D -m 0644 assets/radio-atlas.svg \
  %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/radio-atlas.svg
install -D -m 0644 radio-atlas.desktop \
  %{buildroot}%{_datadir}/applications/radio-atlas.desktop

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/radio-atlas.desktop
# The helpers are shell/python/lua programs; a syntax error ships as a broken
# player rather than a failed build, so check the shells here.
for helper in %{buildroot}%{_datadir}/%{name}/radio-fetch \
    %{buildroot}%{_datadir}/%{name}/radio-player \
    %{buildroot}%{_datadir}/%{name}/radio-state \
    %{buildroot}%{_datadir}/%{name}/radio-session \
    %{buildroot}%{_datadir}/%{name}/radio-sandbox \
    %{buildroot}%{_datadir}/%{name}/bin/radio-atlas \
    %{buildroot}%{_bindir}/radio-atlas; do
  bash -n "$helper"
done
test -f %{buildroot}%{_datadir}/%{name}/shell.qml
test -L %{buildroot}%{_datadir}/%{name}/Ui
test -L %{buildroot}%{_datadir}/%{name}/Commons

%files
%license LICENSE
%doc README.md
%{_bindir}/radio-atlas
%{_datadir}/%{name}
%{_datadir}/icons/hicolor/scalable/apps/radio-atlas.svg
%{_datadir}/applications/radio-atlas.desktop

%changelog
* Wed Dec 03 2026 wegweg7979 <diode-crumble-0h@icloud.com> - 0.3.0-1
- First release as an app: a Quickshell config with its own window instead of a
  bar widget summoning a panel through Omarchy's shell. Closing the window quits,
  relaunching raises the running one, and Hyprland tiles it like any other app.
