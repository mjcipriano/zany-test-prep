#!/usr/bin/env bash
# Runs every test in integration_test/ on the connected Android device or
# emulator, one file after another, and fails if any of them failed. Used by
# .github/workflows/device-smoke.yml: the emulator action runs each line of its
# script in a shell of its own, so anything longer than a line lives here.
#
#   tools/dev/device_tests.sh                               # all of them
#   tools/dev/device_tests.sh integration_test/app_test.dart
set -uo pipefail
cd "$(dirname "$0")/../.."

package=ai.zanybot.zany_test_prep
startup=integration_test/startup_test.dart
tests=("$@")
[ ${#tests[@]} -gt 0 ] || tests=(integration_test/*_test.dart)

# `flutter test` installs the app for each file and removes it afterwards, so
# the permission to notify can only be given while a test is already running.
# app_test.dart waits for it; without it Android would ask on the screen.
while true; do
  adb shell pm grant "$package" android.permission.POST_NOTIFICATIONS >/dev/null 2>&1
  sleep 3
done &
granting=$!
trap 'kill "$granting" 2>/dev/null' EXIT

failed=()
for test in "${tests[@]}"; do
  echo "== $test"
  flutter test "$test" --timeout 15m --reporter expanded || failed+=("$test")
  if [ "$test" = "$startup" ]; then
    # Again, compiled as a release is: the times of a debug build mislead.
    echo "== $test, in profile mode"
    flutter drive --profile --driver=test_driver/integration_test.dart --target="$test" ||
      failed+=("$test (profile)")
  fi
done

if [ ${#failed[@]} -gt 0 ]; then
  echo "Failed: ${failed[*]}"
  exit 1
fi
echo "All ${#tests[@]} files passed."
