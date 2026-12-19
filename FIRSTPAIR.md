# The Rattle Guide

slug: rattle-guide
shelf: programming
default_edition: full

## Ownership

This repository owns the reading editions, metadata and art. See NOTICE for
the upstream guide. First Pair owns the catalog and delivery.

## Build

From this directory run both commands on a clean pushed revision.

```sh
~/src/firstpair/publishing/scripts/build-library-book.sh --repo-root "$PWD"
~/src/firstpair/publishing/scripts/build-library-book.sh --repo-root "$PWD" --config book.build.dudley.json
```

## Publish

After full release approval, run in ~/src/firstpair. Verify each release
before continuing as described in MANUAL.md.

```sh
npm run library:publish -- ~/src/rattle-guide --full --version-label "Original Edition"
npm run library:publish -- ~/src/rattle-guide/dist-dudley --full --slug rattle-guide --shelf programming --version dudley --version-label "Dudley Edition"
```
