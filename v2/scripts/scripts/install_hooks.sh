#!/usr/bin/env bash
set -e

HOOK_PATH=".git/hooks/pre-commit"

cat << 'EOF' > "$HOOK_PATH"
#!/usr/bin/env bash
set -e

echo "Running Quality Gate checks..."
ruff check src tests
ruff format --check src tests
pytest -q
echo "All checks passed!"
EOF

chmod +x "$HOOK_PATH"
echo "Pre-commit hook installed successfully at $HOOK_PATH"