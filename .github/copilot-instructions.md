# CometVisu Website - Copilot Instructions

## Project Overview

This is the **CometVisu Website** project - a Hugo-based static website for the CometVisu smarthome visualization project. The website is designed to be deployed on GitHub Pages.

## Technology Stack

- **Static Site Generator**: Hugo (v0.131.0+ extended)
- **Languages**: HTML templates (Go templates), CSS, JavaScript
- **Deployment**: GitHub Actions → GitHub Pages
- **Bilingual**: German (default) and English

## Project Structure

```
website/
├── .github/
│   └── workflows/
│       └── website.yml      # GitHub Actions deployment workflow
├── content/
│   ├── _index.md            # German content
│   └── _index.en.md         # English content
├── layouts/
│   ├── index.html           # German homepage template
│   ├── index.en.html        # English homepage template
│   └── _default/
│       └── baseof.html      # Base template
├── static/
│   ├── css/
│   │   └── style.css        # Main stylesheet
│   ├── js/
│   │   └── main.js          # JavaScript
│   └── images/
│       ├── comet_icon_512x512_ff8000.png  # Logo
│       ├── favicon.ico
│       └── tile-demo.svg
├── scripts/                 # Version selection and local/CI builds
├── hugo.toml                # Hugo configuration
└── README.md
```

## Configuration

### Hugo Configuration (`hugo.toml`)

Key parameters:
- `versionPath`: Selects the homepage demo and API alias
  - `"develop"` for develop branch
  - `"latest"` for master branch
- `docsBaseUrl`: Base URL for CometVisu documentation (`https://www.cometvisu.org/`)

```toml
[params]
  versionPath = "develop"  # or "latest" for master branch
  docsBaseUrl = "https://www.cometvisu.org/"
```

### Version Path Mapping

The `versionPath` parameter corresponds to the selected CometVisu branch:
| Branch | versionPath |
|------------------|-------------|
| `master`         | `"latest"`  |
| `develop`        | `"develop"` |

## Color Scheme

The website uses the official CometVisu orange color scheme:

```css
:root {
    --primary: #ff8000;        /* CometVisu Orange */
    --secondary: #ffb347;      /* Light Orange */
    --bg-dark: #0d0d0d;        /* Dark Background */
    --bg-card: #1a1a1a;        /* Card Background */
    --bg-elevated: #242424;    /* Elevated Surface */
    --text-primary: #ffffff;
    --text-secondary: #a0a0a0;
    --border-color: #333333;
    --glow: rgba(255, 128, 0, 0.4);
}
```

## URL Patterns

Documentation uses `latest` and `develop` aliases. The homepage demo and API
use `versionPath`:

```html
{{- $version := .Site.Params.versionPath -}}

<!-- Documentation -->
{{ "docs/de/latest/manual/" | relURL }}

<!-- Demo -->
{{ printf "demo/%s/" $version | relURL }}

<!-- API Viewer (English only) -->
{{ printf "api/%s/" $version | relURL }}
```

### Generated URL Examples

With `versionPath = "develop"`:
- Manual: `/docs/de/latest/manual/`
- Demo: `/demo/develop/`
- API: `/api/develop/`

## External Resources

These resources are built from the configured CometVisu branch checkouts:

1. **Manual (DE/EN)**: Sphinx documentation with screenshots
2. **Demo**: CometVisu test mode build
3. **API Viewer**: Qooxdoo API documentation (for developers)

## Development Commands

```bash
# Start development server
hugo server --port 1313 --bind 0.0.0.0

# Build for production
hugo --gc --minify

# Build the configured CometVisu versions locally
make versions
```

## GitHub Actions Workflow

The workflow (`.github/workflows/website.yml`) triggers on:
- Push to `main` or `develop` branches
- Manual workflow dispatch
- Daily schedule

It builds the Hugo site and deploys to GitHub Pages.

## Important Notes

### CORS Limitations

The CometVisu demo cannot be embedded in iframes due to CORS restrictions. Instead:
- Demo links open in a new tab
- Demo cards provide direct links to different demo configurations

### Language Switching

Language switch links use Hugo's `relURL` and `relLangURL` functions to work correctly when deployed in subdirectories:

```html
<!-- German to English -->
<a href="{{ "en/" | relURL }}" class="lang-switch">EN</a>

<!-- English to German -->
<a href="{{ "" | relLangURL }}" class="lang-switch">DE</a>
```

### Logo and Favicon

The official CometVisu logo is located at:
- Source: `source/resource/icons/comet_icon_512x512_ff8000.png` in CometVisu
- Website: `static/images/comet_icon_512x512_ff8000.png`

## Content Sections

The homepage includes:
1. **Hero**: Introduction with demo link
2. **Features**: Tile structure highlights
3. **Customization**: 5 levels of customization options
4. **Backends**: KNX, openHAB, MQTT integration
5. **Demo**: Links to Tile and Pure structure demos
6. **CTA**: Installation and configuration links
7. **Footer**: Documentation, Community, Project links (including API Reference)

## Best Practices

1. Always use Hugo template variables for documentation URLs
2. Maintain the built branches in `scripts/docs-branches.json`
3. Test language switching in subdirectory deployments
4. Keep demo links as external (new tab) due to CORS
5. API Viewer is placed discreetly in footer (developer-focused)
