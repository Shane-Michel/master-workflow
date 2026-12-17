#!/bin/sh
awk '$1 == "open" { count++ } END { print count + 0 }' "$1"
