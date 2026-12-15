#!/bin/sh
set -eu
src=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
dest="$HOME/.local/share/repomap"
mkdir -p "$dest" "$HOME/.local/bin"
cp "$src/repomap.py" "$src/universal.py" "$src/index.html" "$dest/"
cat > "$HOME/.local/bin/repomap" <<'EOF'
#!/bin/sh
exec python3 "$HOME/.local/share/repomap/repomap.py" "$@"
EOF
chmod +x "$HOME/.local/bin/repomap"
printf '%s\n' 'Installed. Add ~/.local/bin to PATH if needed (fish: fish_add_path ~/.local/bin).'
