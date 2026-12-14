# Styles Architecture (SDLG Warranty Portal)

Production `app.html` loads **3 consolidated CSS bundles** (down from 12 separate stylesheet requests), preserving the exact cascade order relative to inline styles:

1. `styles/core.css` (before inline `<style>`):
   - `sdlg-design-tokens.css`
   - `sdlg-base.css`
2. `styles/components.css` (before inline `<style>`):
   - `sdlg-components.css`
   - `sdlg-ops-clean-v1.css`
   - `sdlg-modern-refresh.css`
   - `sdlg-responsive.css`
   - `sdlg-ux-polish-v3.css`
   - `sdlg-claims-ui-fix.css`
   - `sdlg-overview-v1.css`
3. `styles/theme.css` (after inline `<style>`):
   - `sdlg-dashboard-polish.css`
   - `sdlg-industrial-theme.css`
   - `sdlg-claim-detail-toolbar-fix.css`
   - `sdlg-enterprise-facelift.css`

## Updating Styles
Edit the source `styles/sdlg-*.css` layer files, then regenerate the 3 production bundles:

```bash
python3 scripts/build-css-bundles.py
```

`scripts/apply_identity_branding.py` wires the 3 bundles into `_site/app.html` on every GitHub Pages deploy, and `modules/perf-runtime.js` automatically skips legacy dynamic CSS injection when `data-sdlg-css-bundle="3"` is present.
