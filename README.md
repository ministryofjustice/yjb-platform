# YJB Platform

A monorepo to contain applications running  the new Youth Justice Platform.

## Steps to run the apps

### Prerequisites

- Node 26, recommended install `nvm` via `brew`
  
  ```sh
  brew install nvm
  ```

  Then add to your `~/.zshrc`:

  ```sh
  export NVM_DIR="~/.nvm"
  [ -s "$(brew --prefix nvm)/nvm.sh" ] && . "$(brew --prefix nvm)/nvm.sh"
  ```

  Then call

  ```sh
  nvm install 26
  ```

- [Docker Engine](https://www.docker.com/products/docker-desktop/)

- An `.env` file:

  ```sh
  touch .env
  ```

### To run the applications in Docker

1. `npm install`
1. `docker compose up --build -d` to build the applications then spin them up in detached state

Then your applications are available on <http://localhost:3000> for the UI and <http://localhost:3001> for the API.

Running <http://localhost:3000/api-test-proxy> will confirm that the UI is able to connect to the API server and should return a JSON object.

## Prototypes

Clickable HTML prototypes of proposed changes live in [`prototypes/`](prototypes/README.md). They open straight from your computer, and you can share one by zipping its folder.

## Linting Markdown

Markdown in this repo is checked with [markdownlint](https://github.com/DavidAnson/markdownlint). The rules are in `.markdownlint.jsonc` at the repo root: the defaults, with line length (MD013) turned off because wide tables can't be wrapped.

### Set-up

You need the Node version in "Prerequisites" above. Then, once after cloning or pulling, run this from the repo root:

```sh
npm install
```

If `npm install` fails because `~/.npm` holds files owned by root, run `npm install --cache "$TMPDIR/npm-cache"` instead.

### Checking files

From the repo root:

```sh
npm run lint:md                          # every Markdown file in the repo
npm run lint:md -- path/to/file.md       # only the files you name
```

It lists each problem with its file, line and rule, or reports that the files are clean.

### Rules for a folder

To change the rules for one folder and the folders inside it, add a `.markdownlint.jsonc` there. It amends the rules above it for those files only. For example, `{ "MD033": false }` allows inline HTML in that folder. A config that sets `"default"` starts afresh: `{ "default": false }` turns every rule off. Name rules by their ID, such as `MD033`, not their alias.

When it checks every file, it skips `node_modules/`, `.git/`, `.claude/` and any `restricted-documents/` folder.
