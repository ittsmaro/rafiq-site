# رفيق — landing page

Static site for the Rafiq Android app. No framework, no build step, no dependencies.
Open `index.html` and it runs.

## Files

```
index.html            the whole page (Arabic copy is in the HTML, English sits beside it)
assets/css/style.css  all styling
assets/js/main.js     theme + language + reveal + download link
assets/img/           screenshots, favicon, share image
```

## Publish on GitHub Pages

1. Put these files at the root of the repo (index.html at the top level).
2. Settings → Pages → Source: `Deploy from a branch` → branch `main`, folder `/ (root)`.
3. The page appears at `https://<owner>.github.io/<repo>/` — live at
   `https://ittsmaro.github.io/rafiq-site/`.

Note: GitHub Pages from a **private** repository needs a paid GitHub plan. On a free
account the repo has to be public for Pages to serve.

## The download button

Every download button carries `class="js-apk"` and this placeholder href:

```
https://github.com/ittsmaro/rafiq-site/releases/latest/download/rafiq.apk
```

Change it in **one** place: set `APK_URL` at the top of `assets/js/main.js` and every
button follows. (Or edit the three `href`s in index.html — they are identical.)

Use `releases/latest/download/` and always attach the release asset under the same
file name (`rafiq.apk`). Then the link keeps working for every future version, which
is what the page promises: "download the new version from the same link".

If instead you pin a version (`.../releases/download/v1.16/rafiq-v1.16.apk`), you have
to edit the page on every release.

## The contact button

The contact buttons carry `class="js-contact"` and ship hidden. Set `CONTACT_EMAIL` at the
top of `assets/js/main.js` (for example `'hello@rafiq.app'`) and both of them appear — one
in the closing section, one in the footer — each opening `mailto:` with that address.
While it is empty they are not rendered at all, so the page never shows a dead contact link.

## Screenshots

The screens section shows five images, one per tab. Which file it shows depends on two
things at once: the page theme and the page language.

```
assets/img/shots/<tab>-<theme>-<lang>.webp

tab    today · library · quotes · insights · settings
theme  light · dark
lang   ar · en
```

That is 20 files (5 × 2 × 2). A page in Arabic + dark mode shows `*-dark-ar.webp`; switch
the language and the same five slots load `*-dark-en.webp`, instantly, without a reload.

| tab | files |
| --- | --- |
| اليوم / Today | `today-light-ar.webp` `today-dark-ar.webp` `today-light-en.webp` `today-dark-en.webp` |
| المكتبة / Library | `library-…` |
| الاقتباسات / Quotes | `quotes-…` |
| الإحصاءات / Insights | `insights-…` |
| الإعدادات / Settings | `settings-…` |

If a combination is missing the page falls back on its own: the same theme in the other
language, then the light render in the same language, then light + Arabic. So a missing
file never leaves a broken image, but it does show the wrong language — worth fixing
before publishing.

They are 720×1560 WebP (the app renders at 1080×2340, downscaled to 720 wide). The largest
place one of them appears is about 250px wide, so 720 is still around 3× that on a normal
screen: sharp on every display, and the whole set weighs a few hundred KB. Keep the
9:19.2 shape when you replace one; the slot is fixed and the image fills it from the top.

The captions under each image come from the `<figcaption>` in `index.html`, so they follow
the page language on their own.

The hero has no screenshots: it is text only (badge, title, description, two buttons, the
trust line), and the screens section below is what shows the app.

`og.png` (1200×630) is the share card used by `og:image`.

## Editing copy

Every string exists twice, side by side:

```html
<span data-lang="ar">تحميل</span><span data-lang="en">Download</span>
```

CSS hides one of them based on `<html lang>`. There is no translation file and no
runtime dictionary, so nothing can fall out of sync. Arabic is written directly in the
HTML, so the page reads correctly even with JavaScript off.

## Behaviour

- **Language**: saved choice → browser language (`ar*` → Arabic, `en*` → English) → Arabic.
  Switching flips `<html dir>` for the whole page, so the layout mirrors, not just the text.
- **Theme**: `auto` (follows the device) → `light` → `dark` → back to `auto`, saved locally.
  Switching animates colours over ~0.4s.
- **Motion**: scroll reveal via IntersectionObserver, disabled entirely under
  `prefers-reduced-motion: reduce`. No libraries; JS is ~5 KB unminified.
