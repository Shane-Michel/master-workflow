#!/bin/sh
set -eu
actual=$(sh count.sh tickets.txt)
test "$actual" = 2
printf '%s\n' 'PASS: 2 open tickets'
