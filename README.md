# AWS re/Start Labs & Cloud Showcase

A browsable library of hands-on lab work with the **original instructions and screenshots**, plus a troubleshooting knowledge base and notes on the planned AWS showcase.

## Browse the showcase

- **Lab library:** Search and filter the labs, read the instructions in guided steps, and view screenshots beside the related tasks and results. Python exercises also show their `.py` source and sample terminal output.
- **Troubleshooting:** Read the fixes and project-building issues documented in [the knowledge base](docs/troubleshooting-kb.md).
- **Architecture:** Review the static-site design, security approach, and cost planning.
- **Portfolio listing:** See the concise project description in [docs/portfolio-card.md](docs/portfolio-card.md).

The planned showcase target is `https://www.cloudprojects.com`; it is not presented as deployed. The portfolio card is ready to link there after hosting.

## Preview locally

Python 3 is the only build requirement. From the repository root, run:

```powershell
py -3 scripts/build_site.py
py -3 -m http.server 8080 --directory dist
```

Open `http://localhost:8080`. The build creates a complete `dist/` bundle containing the site, searchable lab index, instructions, screenshots, and public documentation. You can also open `site/index.html` directly after building; its generated JavaScript index supports the local `file://` origin.

## Project structure

- `site/` — static pages and styling
- `docs/` — lab index, troubleshooting, architecture, deployment, and portfolio notes
- `scripts/build_site.py` — indexes lab text and screenshots, then assembles the deployable site
- Lab folders — source instruction files and screenshots organized by topic
