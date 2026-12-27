#!/bin/sh
# Headless Chrome sometimes never exits after a screenshot. The kit takes CHROME_PATH, so give it this: 12 s, three tries.
for i in 1 2 3; do timeout -k 2 12 google-chrome "$@" && exit 0; done
exit 1
