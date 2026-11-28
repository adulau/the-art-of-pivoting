#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
quarto render book

mkdir -p output
cp book/_book/the-art-of-pivoting.pdf book/_book/the-art-of-pivoting.epub output/
