#!/usr/bin/env python3
"""Build all 9 static localized pages for https://looks-right.github.io/ and optionally render localized OG images."""

import argparse
import html
import json
import os
import subprocess
import tempfile

BASE_URL = "https://looks-right.github.io/"
BETA_VERSION = "1.0.2-beta.3"
# Alphabetical order by ISO 639-1 language code (matches GitHub README)
LANG_ORDER = ["de", "en", "es", "fr", "it", "pl", "ru", "sr", "uk"]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N_DIR = os.path.join(ROOT, "i18n")
SITE_DIR = os.path.join(ROOT, "site")
ASSETS_DIR = os.path.join(SITE_DIR, "assets")


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def load_all() -> list[dict]:
    items = []
    for code in LANG_ORDER:
        p = os.path.join(I18N_DIR, f"{code}.json")
        with open(p, encoding="utf-8") as f:
            items.append(json.load(f))
    return items


def page_url(data: dict) -> str:
    return BASE_URL + data["path"]


def rel_target(current: dict, target: dict) -> str:
    prefix = "" if current["path"] == "" else "../"
    return prefix + target["path"] if target["path"] else (prefix or "./")


def render_page(data: dict, all_langs: list[dict]) -> str:
    prefix = "" if data["path"] == "" else "../"
    canon = page_url(data)
    og_img_abs = BASE_URL + data["og_image"]

    hreflangs = []
    for item in all_langs:
        hreflangs.append(f'  <link rel="alternate" hreflang="{esc(item["lang"])}" href="{esc(page_url(item))}" />')
    hreflangs.append(f'  <link rel="alternate" hreflang="x-default" href="{esc(BASE_URL)}" />')

    lang_links = []
    for item in all_langs:
        curr = ' aria-current="page"' if item["lang"] == data["lang"] else ""
        href = rel_target(data, item)
        lang_links.append(
            f'            <li><a href="{esc(href)}" hreflang="{esc(item["lang"])}" lang="{esc(item["lang"])}"{curr}>{esc(item["native_name"])}</a></li>'
        )

    tile_buttons = []
    drawer_panels = []
    for tile in data["tiles"]:
        tid = esc(tile["id"])
        tile_buttons.append(
            f"""          <button class="tile-btn" type="button" data-row="{esc(tile["row"])}" data-drawer-target="panel-{tid}" aria-controls="panel-{tid}" aria-expanded="false">
            <span class="tile-media">
              <img src="{prefix}assets/photos/{esc(tile["img"])}" width="720" height="900" alt="{esc(tile["alt"])}" loading="lazy" />
            </span>
            <span class="tile-head">
              <span class="tile-title">{esc(tile["title"])}</span>
              <span class="tile-state" aria-hidden="true"></span>
            </span>
            <span class="tile-desc">{esc(tile["desc"])}</span>
          </button>"""
        )
        drawer_panels.append(
            f"""            <div class="drawer-panel" id="panel-{tid}" hidden>
              <div class="drawer-grid">
                <div>
                  <p class="drawer-label">{esc(tile["title"])} · {esc(data["you_ask"])}</p>
                  <p class="drawer-ask">{esc(tile["ask"])}</p>
                  <a class="link-quiet" href="#install">{esc(data["try_own"])}</a>
                </div>
                <div>
                  <div class="drawer-reply-head">
                    <p class="drawer-label">{esc(data["looks_right"])}</p>
                    <button class="btn-close" type="button" data-drawer-close>{esc(data["close"])}</button>
                  </div>
                  <p class="drawer-reply">{tile["reply_html"]}</p>
                </div>
              </div>
            </div>"""
        )

    statements = "\n".join(
        f'            <li><strong>{esc(st["strong"])}</strong> {esc(st["rest"])}</li>'
        for st in data["statements"]
    )

    def steps_html(steps: list[str]) -> str:
        return "\n".join(f"              <li><span>{s}</span></li>" for s in steps)

    tabs = data["tabs"]
    fl = data["footer_links"]
    beta_html = ""
    if BETA_VERSION:
        bv = esc(BETA_VERSION)
        beta_note = esc(data["beta_note"].format(version=BETA_VERSION))
        beta_html = f"""
      <details class="footer-beta">
        <summary>{esc(data["beta_summary"])}</summary>
        <div class="footer-beta-body">
          <p class="footer-beta-note">{beta_note}</p>
          <div class="footer-beta-links">
            <a href="https://github.com/almightypumpkin/looks-right/releases/download/v{bv}/looks-right-gemini-v{bv}.zip">{esc(data["beta_gemini"])}</a>
            <a href="https://github.com/almightypumpkin/looks-right/releases/download/v{bv}/looks-right-v{bv}.zip">{esc(data["beta_standard"])}</a>
            <a href="https://github.com/almightypumpkin/looks-right/releases/tag/v{bv}">{esc(data["beta_notes"])}</a>
          </div>
        </div>
      </details>"""

    return f"""<!doctype html>
<html lang="{esc(data["lang"])}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(data["meta_title"])}</title>
  <meta name="description" content="{esc(data["meta_desc"])}" />
  <link rel="canonical" href="{esc(canon)}" />
{chr(10).join(hreflangs)}

  <meta property="og:type" content="website" />
  <meta property="og:locale" content="{esc(data["og_locale"])}" />
  <meta property="og:site_name" content="Looks Right" />
  <meta property="og:title" content="{esc(data["meta_title"])}" />
  <meta property="og:description" content="{esc(data["og_sub"])}" />
  <meta property="og:url" content="{esc(canon)}" />
  <meta property="og:image" content="{esc(og_img_abs)}" />
  <meta property="og:image:width" content="1280" />
  <meta property="og:image:height" content="640" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(data["meta_title"])}" />
  <meta name="twitter:description" content="{esc(data["og_sub"])}" />
  <meta name="twitter:image" content="{esc(og_img_abs)}" />

  <link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg" />
  <link rel="icon" type="image/png" sizes="32x32" href="{prefix}assets/favicon-32.png" />
  <link rel="apple-touch-icon" sizes="180x180" href="{prefix}assets/icon-180.png" />
  <meta name="theme-color" content="#FFFFFF" />

  <link rel="stylesheet" href="{prefix}styles.css?v=14" />
</head>
<body data-copied="{esc(data["copied"])}" data-copy-fallback="{esc(data["copy_fallback"])}">
  <a class="skip-link" href="#main">{esc(data["skip"])}</a>

  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="#top">
        <img class="brand-mark" src="{prefix}assets/mark.svg" alt="Looks Right" width="34" height="34" />
        <span>Looks Right</span>
      </a>
      <nav class="nav" aria-label="Primary">
        <a href="#examples">{esc(data["nav_examples"])}</a>
        <a href="#install">{esc(data["nav_install"])}</a>
        <a class="nav-github" href="{esc(data["readme_url"])}">{esc(data["nav_github"])}</a>
        <details class="lang-menu" id="lang-menu">
          <summary class="lang-toggle" aria-label="{esc(data["lang_label"])}">
            <span class="lang-current">{esc(data["code"])}</span>
          </summary>
          <ul class="lang-list">
{chr(10).join(lang_links)}
          </ul>
        </details>
      </nav>
    </div>
  </header>

  <main id="main">
    <section class="hero" id="top">
      <div class="container">
        <div class="hero-copy">
          <h1>{esc(data["hero_h1"])}</h1>
          <p class="hero-lead">{esc(data["hero_lead"])}</p>
          <div class="hero-actions">
            <a class="btn-dark" href="#install">{esc(data["hero_cta"])}</a>
            <a class="link-quiet" href="#examples">{esc(data["hero_secondary"])}</a>
          </div>
        </div>
        <div class="hero-media">
          <img src="{prefix}assets/photos/hero.jpg" width="1600" height="900" alt="{esc(data["hero_alt"])}" />
        </div>
      </div>
    </section>

    <section class="tiles-section" id="examples">
      <div class="container">
        <div class="section-bar">
          <h2 class="editorial-heading">{esc(data["examples_heading"])}</h2>
          <p class="section-hint">{esc(data["examples_hint"])}</p>
        </div>

        <div class="tiles-grid">
{chr(10).join(tile_buttons)}

          <div class="example-drawer" id="example-drawer" hidden>
{chr(10).join(drawer_panels)}
          </div>
        </div>
      </div>
    </section>

    <section class="spread-section">
      <div class="container spread-grid">
        <div class="spread-media">
          <img src="{prefix}assets/photos/editorial-coat.jpg" width="900" height="1200" alt="{esc(data["spread_alt"])}" loading="lazy" />
        </div>
        <div class="spread-copy">
          <h2 class="editorial-heading">{esc(data["spread_heading"])}</h2>
          <p class="spread-text">{esc(data["spread_text"])}</p>
          <ul class="statements">
{statements}
          </ul>
        </div>
      </div>
    </section>

    <section class="install-section" id="install">
      <div class="container install-grid">
        <div class="install-intro">
          <h2 class="editorial-heading">{esc(data["install_heading"])}</h2>
          <p>{esc(data["install_lead"])}</p>
          <div class="starter-note" id="starter-note" aria-live="polite">
            <p class="drawer-label">{esc(data["starter_label"])} · <span class="starter-platform" id="starter-platform">{esc(tabs[0])}</span></p>
            <p class="starter-hint" data-starter-hint="gemini">{data["starter_hints"]["gemini"]}</p>
            <p class="starter-hint" data-starter-hint="claude" hidden>{data["starter_hints"]["claude"]}</p>
            <p class="starter-hint" data-starter-hint="chatgpt" hidden>{data["starter_hints"]["chatgpt"]}</p>
            <p class="starter-hint" data-starter-hint="cli" hidden>{data["starter_hints"]["cli"]}</p>
            <p class="starter-hint starter-hint-live" id="starter-hint-live" hidden></p>
            <p class="starter-text" id="starter-msg">{esc(data["starter_text"])}</p>
            <button class="btn-text" type="button" data-copy-target="starter-msg">{esc(data["copy"])}</button>
          </div>
        </div>

        <div data-tabs="install">
          <div class="tablist" role="tablist" aria-label="AI app">
            <button class="tab-btn" type="button" role="tab" id="tab-gemini" aria-controls="panel-gemini" aria-selected="true">{esc(tabs[0])}</button>
            <button class="tab-btn" type="button" role="tab" id="tab-claude" aria-controls="panel-claude" aria-selected="false" tabindex="-1">{esc(tabs[1])}</button>
            <button class="tab-btn" type="button" role="tab" id="tab-chatgpt" aria-controls="panel-chatgpt" aria-selected="false" tabindex="-1">{esc(tabs[2])}</button>
            <button class="tab-btn" type="button" role="tab" id="tab-cli" aria-controls="panel-cli" aria-selected="false" tabindex="-1">{esc(tabs[3])}</button>
          </div>

          <div class="tabpanel" role="tabpanel" id="panel-gemini" aria-labelledby="tab-gemini">
            <div class="install-cta">
              <a class="btn-dark" href="https://github.com/almightypumpkin/looks-right/releases/latest/download/looks-right-gemini.zip">{esc(data["gemini_btn"])}</a>
            </div>
            <ol class="install-steps">
{steps_html(data["gemini_steps"])}
            </ol>
            <p class="install-note">{esc(data["gemini_note"])}</p>
            <details class="more-details">
              <summary>{esc(data["gemini_more_summary"])}</summary>
              <p>{data["gemini_more_html"]}</p>
            </details>
          </div>

          <div class="tabpanel" role="tabpanel" id="panel-claude" aria-labelledby="tab-claude" hidden>
            <div class="install-cta">
              <a class="btn-dark" href="https://github.com/almightypumpkin/looks-right/releases/latest/download/looks-right.zip">{esc(data["claude_btn"])}</a>
            </div>
            <ol class="install-steps">
{steps_html(data["claude_steps"])}
            </ol>
            <details class="more-details">
              <summary>{esc(data["claude_more_summary"])}</summary>
              <p>{data["claude_more_html"]}</p>
            </details>
          </div>

          <div class="tabpanel" role="tabpanel" id="panel-chatgpt" aria-labelledby="tab-chatgpt" hidden>
            <div class="install-cta">
              <a class="btn-dark" href="https://github.com/almightypumpkin/looks-right/releases/latest/download/looks-right.zip">{esc(data["chatgpt_btn"])}</a>
            </div>
            <ol class="install-steps">
{steps_html(data["chatgpt_steps"])}
            </ol>
            <details class="more-details">
              <summary>{esc(data["chatgpt_more_summary"])}</summary>
              <p>{data["chatgpt_more_html"]}</p>
            </details>
          </div>

          <div class="tabpanel" role="tabpanel" id="panel-cli" aria-labelledby="tab-cli" hidden>
            <div class="cmd-row">
              <pre id="cmd-npx">npx skills add almightypumpkin/looks-right</pre>
              <button class="btn-text" type="button" data-copy-target="cmd-npx">{esc(data["copy"])}</button>
            </div>
            <div class="cmd-row">
              <pre id="cmd-cc">/plugin marketplace add almightypumpkin/looks-right
/plugin install looks-right@looks-right</pre>
              <button class="btn-text" type="button" data-copy-target="cmd-cc">{esc(data["copy"])}</button>
            </div>
            <p class="cmd-meta">{data["cli_meta_html"]}</p>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <div class="footer-top">
        <div class="footer-brand">
          <img src="{prefix}assets/mark.svg" alt="" width="24" height="24" />
          <span>Looks Right</span>
        </div>
        <div class="footer-links">
          <a href="{esc(data["readme_url"])}">{esc(fl[0])}</a>
          <a href="{esc(data["install_url"])}">{esc(fl[1])}</a>
          <a href="https://github.com/almightypumpkin/looks-right/blob/main/CHANGELOG.md">{esc(fl[2])}</a>
          <a href="https://github.com/almightypumpkin/looks-right/issues/new/choose">{esc(fl[3])}</a>
          <a href="https://github.com/almightypumpkin/looks-right/blob/main/LICENSE">{esc(fl[4])}</a>
        </div>
      </div>
      <p class="footer-note">
        {esc(data["footer_note"])}
      </p>{beta_html}
    </div>
  </footer>

  <script src="{prefix}app.js?v=14" defer></script>
</body>
</html>
"""


def render_og_card(data: dict, tmp_dir: str) -> None:
    headline = data["og_headline"]
    n = len(headline)
    if n <= 36:
        h_size = 48
    elif n <= 50:
        h_size = 42
    else:
        h_size = 38

    mark_path = os.path.join(ASSETS_DIR, "mark.svg")
    knit_path = os.path.join(ASSETS_DIR, "photos", "tile-fabric.jpg")
    out_path = os.path.join(SITE_DIR, data["og_image"])
    html_path = os.path.join(tmp_dir, f"og-{data['lang']}.html")

    doc = f"""<!doctype html>
<html lang="{esc(data["lang"])}">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1280px;
    height: 640px;
    overflow: hidden;
    background: #FFFFFF;
    color: #111111;
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Helvetica, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .grid {{
    width: 1280px;
    height: 640px;
    display: grid;
    grid-template-columns: 640px 640px;
  }}
  .left {{
    padding: 64px 56px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #FFFFFF;
  }}
  .mark {{
    width: 92px;
    height: 92px;
    display: block;
  }}
  .headline {{
    font-size: {h_size}px;
    font-weight: 400;
    line-height: 1.09;
    letter-spacing: -0.025em;
    color: #111111;
    max-width: 510px;
  }}
  .sub {{
    margin-top: 18px;
    font-size: 18px;
    font-weight: 400;
    line-height: 1.45;
    color: #595959;
    max-width: 480px;
  }}
  .meta {{
    font-size: 12px;
    font-weight: 400;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #8C8C8C;
  }}
  .right {{
    width: 640px;
    height: 640px;
    overflow: hidden;
    background: #F3F3F3;
  }}
  .right img {{
    display: block;
    width: 640px;
    height: 640px;
    object-fit: cover;
    object-position: center;
  }}
</style>
</head>
<body>
  <div class="grid">
    <div class="left">
      <img class="mark" src="file://{mark_path}" alt="Looks Right" />
      <div>
        <div class="headline">{esc(headline)}</div>
        <div class="sub">{esc(data["og_sub"])}</div>
      </div>
      <div class="meta">{esc(data["og_meta"])}</div>
    </div>
    <div class="right">
      <img src="file://{knit_path}" alt="" />
    </div>
  </div>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)

    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--window-size=1280,640",
            f"--screenshot={out_path}",
            f"file://{html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Rendered {data['og_image']} ({h_size}px headline)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-og", action="store_true", help="Re-render all localized 1280x640 OG images via Chrome headless")
    args = parser.parse_args()

    all_langs = load_all()
    for data in all_langs:
        out_dir = os.path.join(SITE_DIR, data["path"]) if data["path"] else SITE_DIR
        os.makedirs(out_dir, exist_ok=True)
        out_file = os.path.join(out_dir, "index.html")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(render_page(data, all_langs))
        print(f"Built {os.path.relpath(out_file, ROOT)}")

    if args.render_og:
        with tempfile.TemporaryDirectory() as tmp_dir:
            for data in all_langs:
                render_og_card(data, tmp_dir)


if __name__ == "__main__":
    main()
