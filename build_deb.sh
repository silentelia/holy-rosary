#!/bin/sh
# Build rosary-app_<version>_all.deb from this source tree.
set -e
cd "$(dirname "$0")"
VER=$(sed -n 's/^version = "\(.*\)\.0"/\1/p' pyproject.toml)
[ -n "$VER" ] || { echo "no version in pyproject.toml" >&2; exit 1; }
# the staging tree goes in a temporary directory: some filesystems (and git checkouts on them)
# do not let us set the modes a package needs
PKG=$(mktemp -d)
trap 'rm -rf "$PKG"' EXIT
chmod 755 "$PKG"   # the package root entry must not be private
pkg=$PKG
mkdir -p "$pkg/DEBIAN"
mkdir -p "$pkg/usr/bin" "$pkg/usr/lib/python3/dist-packages" "$pkg/usr/share/applications" \
         "$pkg/usr/share/icons/hicolor/256x256/apps" "$pkg/usr/share/pixmaps" "$pkg/usr/share/doc/rosary-app"
cp -r rosary_app "$pkg/usr/lib/python3/dist-packages/"
rm -rf "$pkg/usr/lib/python3/dist-packages/rosary_app/__pycache__"
printf '#!/bin/sh\nexec /usr/bin/python3 -m rosary_app.main "$@"\n' > "$pkg/usr/bin/rosary-app"
chmod 755 "$pkg/usr/bin/rosary-app"
cat > "$pkg/usr/share/applications/rosary-app.desktop" <<'EOF'
[Desktop Entry]
Type=Application
Name=Holy Rosary
Name[ar]=المسبحة الوردية
Comment=Step-by-step Holy Rosary and Divine Mercy Chaplet (Arabic / English)
Comment[ar]=المسبحة الوردية ومسبحة الرحمة الإلهية خطوة بخطوة (عربي / إنجليزي)
Exec=rosary-app
Icon=rosary-app
Categories=Utility;Education;
Terminal=false
StartupWMClass=rosary-app
EOF
cp rosary_app/icon.png "$pkg/usr/share/icons/hicolor/256x256/apps/rosary-app.png"
cp rosary_app/icon.png "$pkg/usr/share/pixmaps/rosary-app.png"
cp docs/copyright "$pkg/usr/share/doc/rosary-app/copyright"
gzip -9nc docs/changelog > "$pkg/usr/share/doc/rosary-app/changelog.Debian.gz"
cat > "$pkg/DEBIAN/control" <<EOF
Package: rosary-app
Version: $VER
Architecture: all
Section: utils
Priority: optional
Maintainer: Silent Elia <neocairoan@gmail.com>
Installed-Size: $(du -sk "$pkg/usr" | cut -f1)
Depends: python3 (>= 3.10), python3-pyside6.qtwidgets | python3-pyqt5
Recommends: fonts-noto-core, fonts-noto-ui-core
Description: Holy Rosary prayer companion (Arabic / English)
 Step-by-step Holy Rosary and Divine Mercy Chaplet with the day's mysteries,
 a bead progress view and an Arabic / English switch.
EOF
printf '#!/bin/sh\nset -e\ncommand -v update-desktop-database >/dev/null 2>&1 && update-desktop-database -q /usr/share/applications || true\nexit 0\n' > "$pkg/DEBIAN/postinst"
chmod 755 "$pkg/DEBIAN/postinst"
# data files are readable, not executable
find "$pkg/usr" -type f ! -path "$pkg/usr/bin/*" -exec chmod 644 {} +
find "$pkg/usr" -type d -exec chmod 755 {} +
find "$pkg" -exec touch -d '2022-01-01 07:00:00' {} +
dpkg-deb --build "$pkg" "/downloads/rosary-app_${VER}_all.deb"
echo "built /downloads/rosary-app_${VER}_all.deb"
