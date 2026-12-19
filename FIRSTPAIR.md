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
cp metadata.dudley.yaml dist-dudley/metadata.yaml
```

## Publish

After full release approval, run in ~/src/firstpair. Verify each release
before continuing as described in MANUAL.md.

```sh
npm run library:publish -- ~/src/rattle-guide --full --version-label "Original Edition"
npm run library:publish -- ~/src/rattle-guide/dist-dudley --full --slug rattle-guide --shelf programming --version dudley --version-label "Dudley Edition"
```

The Dudley build runs `python3 scripts/assemble.py`. It keeps `book/dudley.md`
as the opening and inserts scenes from `book/conversations.md` after matching
sections of `book/original.md`. The build checks every original paragraph in
order. Edit those sources directly. The assembled manuscript lives in build/.

The 1.1.1 Dudley edition corrects the compiler’s address on the cover.
Its manuscript is unchanged from e4cf2e4b. Use the artwork in
`cover/rattle-cover.png` for this edition and keep the Team cover
for the original edition.
