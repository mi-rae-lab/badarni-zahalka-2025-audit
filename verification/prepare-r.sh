#!/usr/bin/env bash
# Optional isolated R installation from a local Ubuntu package.
set -euo pipefail
test ! -e "$2"
echo "df99ab5948f6cf56dab735d882ff980c10e3c731581b48eb6cd8da4808fc80b9  $1" | sha256sum -c --quiet
dpkg-deb -x "$1" "$2"
dest=$(realpath "$2")
for file in Makeconf Renviron.site Rprofile.site ldpaths repositories; do
    ln -sfn "$dest/etc/R/$file" "$dest/usr/lib/R/etc/$file"
done
ln -sfn Renviron.ucf "$dest/usr/lib/R/etc/Renviron"
mkdir "$dest/bin"
cat > "$dest/bin/Rscript" <<'END'
#!/usr/bin/env bash
set -eu
export R_HOME="$(cd "$(dirname "$0")"/../usr/lib/R && pwd)"
export LD_LIBRARY_PATH="$R_HOME/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
exec "$R_HOME/bin/exec/R" --vanilla --slave -f "$1"
END
chmod +x "$dest/bin/Rscript"
