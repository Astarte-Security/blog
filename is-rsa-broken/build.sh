#!/bin/sh
# Build the single-file deck:
#  1. regenerate the Sources slides from every link on the slides
#  2. join the parts in order
#  3. turn <x-tweet> tags into tweet cards and inline the images (tools/expand.py)
cd "$(dirname "$0")" && python3 tools/gen_sources.py && cat src/[0-9]*.html > .joined.html \
  && python3 tools/expand.py .joined.html index.html && rm -f .joined.html && wc -c index.html
