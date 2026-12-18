# gama.ppa

Debian/Ubuntu repository of the [GAMA platform](https://gama-platform.org), served on https://ppa.gama-platform.org.

## Install GAMA

```bash
sudo apt update
sudo apt install ca-certificates
echo "deb [trusted=yes] https://ppa.gama-platform.org ./" | sudo tee -a /etc/apt/sources.list
sudo apt update
sudo apt install gama-platform-jdk
```

The packages available are listed on https://ppa.gama-platform.org:

- `gama-platform-jdk`: GAMA with its own JDK
- `gama-platform`: GAMA using the JDK of the system
- `gama-platform-alpha` and `gama-platform-jdk-alpha`: the latest pre-release, when it is more recent than the stable release. Unstable, not recommended for normal use

## How it works

- Only the index of the repository is hosted here, in [`public/`](public). The packages stay in the [releases of GAMA](https://github.com/gama-platform/gama/releases): [`public/_redirects`](public/_redirects) sends `download/<tag>/<file>` there.
- The release workflow of GAMA starts [`deploy.yml`](.github/workflows/deploy.yml) with the tag of the release. It downloads the packages, updates the index with [`scripts/update_repository.py`](scripts/update_repository.py) and commits it.
- Cloudflare Pages publishes `public/` at each commit on `main`.

To publish a release by hand:

```bash
gh workflow run deploy.yml -R gama-platform/gama.ppa -f tag=<release tag>
```

## Hosting

- Cloudflare Pages project connected to this repository, with no framework, an empty build command and `public` as build output directory
- Secrets used to commit: `BOT_GH_EMAIL` and `BOT_GH_NAME` (the name and email of the bot account)
