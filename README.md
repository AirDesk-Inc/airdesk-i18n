# AirDesk i18n

Translation catalogs for every AirDesk app (Windows, macOS, Linux desktop,
Android, iOS). Every platform reads the same files, so a language added here
shows up on desktop and mobile in the next app build. No app code changes are
needed.

The translations of the website, [airdesk.co.kr](https://airdesk.co.kr), are in
[`web/`](#website-translations).

## Layout

```text
languages.tsv                    language registry (the only language list)
<code>/LC_MESSAGES/repc.po       UI strings: desktop Slint UI + mobile screens (required)
<code>/LC_MESSAGES/native.po     desktop native strings: overlay toolbar etc. (optional)
tools/catalog.py                 status / check / add / sync (Python 3 stdlib only)
web/<code>.json                  website texts, one file per language
tools/web.py                     check the website texts (Python 3 stdlib only)
```

- Catalogs are gettext `.po` files. **`msgid` is the English source text.**
  An empty `msgstr` (or a `#, fuzzy` entry) shows English.
- `en` is the source language. The English catalogs may supply alternate
  wording. `sync` leaves them as they are.
- `ko` is the reference catalog: it translates every msgid in use, and new
  languages are scaffolded from its msgids.
- Keep both Korean catalogs complete. Other languages may be partial.
- `msgctxt` separates one English word that needs two translations
  (for example `Off` as a status value vs. an effect state).
- Keep `{name}` style placeholders unchanged in translations. Word order may
  change; the placeholder set may not.

## languages.tsv

```text
ko	한국어
en	English
ja	日本語
```

- One line = `<code><TAB><language name written in that language>`.
  Codes are BCP 47 (`fr`, `pt-BR`, `zh-Hant`).
- **Append only.** Mobile apps store the line index as the user's language
  setting, so reordering or deleting lines changes users' languages.
- The first line (`ko`) stays first: it is the default language.
- Every folder with `LC_MESSAGES/` must be listed (`check` fails otherwise).

## Adding a language

```sh
python tools/catalog.py add pt-BR "Português (Brasil)"
# translate the msgstr lines in pt-BR/LC_MESSAGES/repc.po and native.po
python tools/catalog.py check
python tools/catalog.py status
```

Partly translated languages build and ship; untranslated entries show English.

## How apps load the catalogs (build time)

| Platform | Reads | Mechanism |
|---|---|---|
| Desktop Slint UI | `repc.po` of every registered language | Slint bundled translations (`SLINT_BUNDLE_TRANSLATIONS` → this folder) |
| Desktop native strings | `languages.tsv` + `native.po` | CMake embeds each catalog into the binary |
| Android / iOS | `languages.tsv` + `repc.po` | Cargo `build.rs` embeds each catalog with `include_str!` |

All of them scan `languages.tsv` when the app builds, so a new line + its
folder is picked up automatically. Lookup at runtime: exact code (`pt-BR`,
case and `_` ignored) → base language (`pt`) → the English msgid.

## Website translations

`web/<code>.json` holds every website text in one language, grouped by screen.
`web/en.json` is the source. Most languages were translated by AI and have not
been reviewed by a native speaker, so corrections are very welcome.

To correct a language, edit the text on the right side of each line:

```json
"source-rear-title": "Caméra arrière",
```

- Keep the keys on the left and `{name}` style placeholders unchanged.
- Do not add links, email addresses or HTML.
- Leave product names such as AirDesk, AirDesk Host and Android as they are.
- `en.json` and `ko.json` are written by the AirDesk team and are replaced on
  every update. Open an issue to suggest a change there.
- To add a language, copy `en.json` to `<code>.json`, translate all of it, and
  use the same code as `languages.tsv`. Unlike the app catalogs, a website
  language must be complete.
- Legal documents and blog posts are not translated here.

Run `python tools/web.py check` (or `python tools/web.py check fr`) before you
open a pull request. Merged translations appear on the website after the
AirDesk team reviews and publishes them.

## Contributing

1. Edit or add `.po` files (apps) or `web/*.json` files (website). Keep UTF-8
   and LF line endings.
2. Run `python tools/catalog.py check` and `python tools/web.py check`.
3. Open a pull request. The same checks run there automatically.

## License

MIT. See [LICENSE](LICENSE).
