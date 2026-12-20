# rules/CLAUDE.md

One file per tax year, `<year>.yaml`, with a top-level `tax_year` that must match the file name. Each entry under `rules:` has:

- `value`: an integer or a decimal string, never a float
- `unit`, `description`, optional `irc_section`
- `source`: an official URL (`irs.gov`, `ssa.gov`, `uscis.gov`); the loader rejects anything else

Every value that comes from law or IRS guidance goes here, including statutory values that never change. If no official source confirms a value, leave it out and say so in a comment instead of guessing.

For a new year, copy the previous file, then check every value against that year's official source, including values expected to stay the same, and update each `source`.
