# eider-lang.github.io

**The website of [Eider](https://github.com/eider-lang/eider-lang): <https://eider-lang.github.io>.**

| Address | Made from |
|---|---|
| `/` | `site/`, with the programs of `examples/` and what Eider says about them |
| `/apps/`, `/bao/` | `site/apps/` and `site/bao/`: the programs built with Eider |
| `/docs/` | `docs/site` of eider-lang, by the `eider-doc` of the latest release |
| `/play/` | [eider-playground](https://github.com/eider-lang/eider-playground), with the compiler of the latest release |
| `/registry/` | [registry](https://github.com/eider-lang/registry), which publishes itself |

A push to `main` publishes the site. It is also built again every day, so a new Eider release shows up without a change here; to have it
at once: `gh workflow run site.yml -R eider-lang/eider-lang.github.io`.

## Build it

You need Eider on the `PATH`, clang, Python 3 and Node, and checkouts of eider-lang and eider-playground:

```sh
python3 scripts/build.py ../eider-lang ../eider-playground     # writes _site/
python3 -m http.server -d _site
```

The build runs every program of `examples/` and stops when Eider says something else than the `.txt` file next to it, so the home page
never shows an old message. It also stops when one of these pages links to a file that isn't there.

There are no trackers and no requests to other sites. The fonts (Outfit, Figtree, JetBrains Mono) are under the SIL Open Font License, in
`site/fonts/`. Everything else is under the [Apache License 2.0](LICENSE).
