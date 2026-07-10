# Free Samourai — Clemency Dossier

A petition for a presidential pardon of Keonne Rodriguez and William Lonergan Hill
(S.D.N.Y. No. 24-cr-82).

## Build

Requires Google Chrome (headless) and Python 3.

```
./build.py
```

This injects the logo (`logo.svg`), generates the signatures page from `signers/`,
writes `dossier.html` / `poster.html`, and renders both PDFs.

## Typography

Body and headings are set in **Bitstream Charter**; the only monospaced text is
the PGP block, the build command, and key fingerprints (**Nimbus Mono PS**). To
switch the whole document to the typeface the U.S. Supreme Court requires for
briefs, change one line in each template's `:root`:

```
--serif:"Century Schoolbook L", Georgia, serif;
```

## Editing the content

- `dossier.template.html` — the dossier source. Plain HTML/CSS; edit prose directly.
- `poster.template.html`  — the poster source.
- `__LOGO__` is replaced with `logo.svg` at build time.
- `<!--SIGNERS_INJECT-->` in the dossier template is where signatures are placed.

## Adding a PGP signature (anyone, later)

The signature page is generated from `signers/*.asc`. Each file is a PGP
clear-signed copy of the canonical statement. To add yourself:

1. Put the canonical statement in a file, including your details **inside** the
   signed text so your key covers them:

   ```
   I support a full and unconditional pardon for Keonne Rodriguez and
   William Lonergan Hill. Writing and publishing software is not a crime.
   -- freesamourai.com

   Name: Your Name
   Role: Bitcoin Core contributor / Founder, Example Co.
   Fingerprint: AAAA BBBB CCCC DDDD EEEE  FFFF 0000 1111 2222 3333
   ```

2. Clear-sign it:

   ```
   gpg --clearsign --digest-algo SHA512 statement.txt
   ```

3. Save the output as `signers/<your-handle>.asc` and run `./build.py`.

The build reads `Name:`, `Role:`, and `Fingerprint:` from the signed text and
prints your full signature block. Verify any signer with:

```
gpg --verify signers/<handle>.asc
```

The two `example-open-slot*.asc` files are placeholders. Any file named
`example*.asc` is shown only while there are no real signatures; the moment you
add one real signer, the placeholders drop out automatically, so you do not need
to delete them by hand.
