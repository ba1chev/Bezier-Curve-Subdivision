#!/bin/sh
# runs every command in tests and compares what it prints
# with the .expected file next to it
# usage: tests/run.sh [part of a path, for example split]

cd "$(dirname "$0")/.." || exit 1

passed=0
failed=0
for request in $(find tests -path "*$1*.txt" | sort); do
    actual=$(./build/bezier "$request" 2>&1
        echo "[exit $?]")
    expected=$(cat "${request%.txt}.expected")
    if [ "$actual" = "$expected" ]; then
        passed=$((passed + 1))
    else
        failed=$((failed + 1))
        printf 'FAILED %s\n--- expected\n%s\n--- actual\n%s\n\n' \
            "$request" "$expected" "$actual"
    fi
done

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ] && [ "$passed" -gt 0 ]
