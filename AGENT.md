# AGENT.md

> Context file for AI coding agents. Compatible with Claude Code (CLAUDE.md), GitHub Copilot, Cursor, Codex (AGENTS.md), and others.

## Project Overview

Full-stack development workspace for building servers and applications.
Core directory: `/home/mba/Developer`
Platform: Ubuntu Server 24.04 LTS (Noble Numbat)

## Tech Stack

| Layer | Technology | Version / Notes |
|-------|-----------|-----------------|
| Language | JavaScript/TypeScript | Node.js LTS (ES modules preferred) |
| Language | Python | 3.12+ (venv-based isolation) |
| Language | Rust | stable toolchain via rustup |
| Language | PHP | 8.3+ (Laravel / vanilla) |
| Frontend | Vue.js | Vue 3 (Composition API preferred) |
| Frontend | HTML / CSS | semantic HTML5, modern CSS (Flexbox/Grid) |
| Hosting | Virtualmin (GPL) | web hosting control panel on Apache/Nginx |
| OS | Ubuntu Server | 24.04 LTS |
| Shell | Bash | default login shell |

## Directory Structure

```
/home/mba/Developer/
├── <project>/           # Each project gets its own directory
│   ├── AGENT.md         # Project-specific agent instructions (optional)
│   ├── src/             # Source code
│   ├── tests/           # Test files
│   └── docs/            # Documentation
```

Place a project-level `AGENT.md` in each project root to override or extend these defaults.

## Commands

### JavaScript / TypeScript

```bash
npm install                  # install dependencies
npm run dev                  # start dev server
npm run build                # production build
npm test                     # run tests
npx tsc --noEmit             # type-check without emitting
npx eslint . --fix           # lint and auto-fix
```

### Python

```bash
python3 -m venv .venv        # create virtual environment
source .venv/bin/activate    # activate venv
pip install -r requirements.txt
python -m pytest             # run tests
python -m pytest -x          # stop on first failure
ruff check . --fix           # lint
ruff format .                # format
```

### Rust

```bash
cargo build                  # debug build
cargo build --release        # release build
cargo test                   # run tests
cargo clippy                 # lint
cargo fmt                    # format
cargo run                    # run project
```

### Vue.js

```bash
npm create vue@latest           # scaffold new Vue 3 project
npm run dev                     # Vite dev server with HMR
npm run build                   # production build
npm run preview                 # preview production build
npx vitest                      # run unit tests
npx cypress open                # run e2e tests
```

### PHP

```bash
composer install                # install dependencies
composer require <package>      # add dependency
php artisan serve               # Laravel dev server
php artisan test                # run tests (Laravel)
php -S localhost:8000           # built-in dev server (vanilla)
./vendor/bin/phpunit            # run PHPUnit tests
./vendor/bin/phpstan analyse    # static analysis
./vendor/bin/pint               # code formatting (Laravel)
```

### Virtualmin (Web Hosting)

```bash
# Installation (fresh server only)
wget https://software.virtualmin.com/gpl/scripts/virtualmin-install.sh
sudo sh virtualmin-install.sh                # interactive installer

# Administration
sudo virtualmin list-domains                 # list all virtual servers
sudo virtualmin create-domain --domain example.com --plan Default --pass <pw>
sudo virtualmin modify-domain --domain example.com --enable ssl
sudo virtualmin list-domains --name-only     # list domain names only
sudo virtualmin disable-domain --domain example.com
sudo virtualmin delete-domain --domain example.com

# Webmin/Virtualmin services
sudo systemctl status webmin                 # panel runs on port 10000
sudo systemctl restart webmin
sudo /usr/share/webmin/changepass.pl /etc/webmin root <newpass>  # reset admin pw

# Underlying services managed by Virtualmin
sudo systemctl status apache2               # or nginx
sudo systemctl status mysql                  # or mariadb / postgresql
sudo systemctl status postfix               # mail server
sudo systemctl status dovecot               # IMAP/POP3
sudo systemctl status bind9                  # DNS server
sudo systemctl status proftpd               # FTP server

# SSL certificates (Let's Encrypt)
sudo virtualmin generate-letsencrypt-cert --domain example.com --renew

# Backup & restore
sudo virtualmin backup-domain --domain example.com --dest /backup/
sudo virtualmin restore-domain --source /backup/example.com.tar.gz

# Logs
tail -f /var/log/virtualmin/*                # Virtualmin logs
tail -f /var/log/apache2/example.com_*.log   # per-domain Apache logs
```

### System (Ubuntu 24.04)

```bash
sudo apt update && sudo apt upgrade -y
sudo systemctl status <service>
journalctl -u <service> -f   # follow service logs
ss -tlnp                     # check listening ports
```

## Code Conventions

### JavaScript / TypeScript
- ES modules (`import/export`), not CommonJS (`require`)
- Async/await over raw promises
- camelCase for variables/functions, PascalCase for classes/components

### Python
- snake_case for functions/variables, PascalCase for classes
- Type hints on all public function signatures
- Use `pathlib.Path` over `os.path`

### Rust
- Follow `rustfmt` defaults
- Prefer `thiserror` for library errors, `anyhow` for application errors
- Use `clippy` warnings as errors in CI

### Vue.js
- Composition API (`<script setup>`) over Options API
- Single-file components (`.vue`)
- Use `ref`/`reactive` for state, `computed` for derived values
- Props: define with `defineProps<T>()`, emit with `defineEmits`

### HTML / CSS
- Semantic HTML5 elements (`<header>`, `<nav>`, `<main>`, `<section>`, `<article>`)
- BEM naming for CSS classes (`.block__element--modifier`)
- Mobile-first responsive design with CSS Grid and Flexbox
- CSS custom properties (`--var`) for theming over preprocessor variables
- Prefer native CSS over preprocessors unless project already uses one

### PHP
- PSR-12 coding standard
- PSR-4 autoloading via Composer
- Strict types: `declare(strict_types=1);` in every file
- Type declarations on all function parameters and return types
- Use prepared statements for all database queries

### General
- UTF-8 encoding, LF line endings
- Meaningful variable names over comments
- One concern per file; split when a file exceeds ~300 lines

## Testing

- Write tests alongside implementation, not as an afterthought
- Unit tests live next to source (`__tests__/`, `*_test.rs`, `test_*.py`, `tests/` for PHP)
- Run the relevant test suite before committing
- Prefer real dependencies over mocks when feasible

## Git Conventions

```
feat: add user authentication endpoint
fix: resolve race condition in connection pool
refactor: extract validation into shared module
docs: update API reference for v2 endpoints
test: add integration tests for payment flow
chore: upgrade dependencies to latest LTS
```

- Branch naming: `<type>/<short-description>` (e.g., `feat/auth-endpoint`)
- Keep commits atomic: one logical change per commit
- Never commit secrets, `.env` files, or credentials

## Boundaries

### Always Do
- Run tests before committing
- Use virtual environments for Python projects
- Validate and sanitize all external input (user input, API data, file reads)
- Use parameterized queries for database access (never string interpolation)
- Check that ports are available before binding a server

### Ask First
- Modifying database schemas or migrations
- Changing CI/CD pipeline configuration
- Installing system-level packages (`apt install`)
- Exposing new network ports or endpoints
- Deleting files, branches, or data
- Creating, deleting, or modifying Virtualmin virtual servers
- Changing DNS zones or mail server configuration

### Never Do
- Commit secrets, API keys, or credentials to git
- Run `rm -rf` on directories without explicit confirmation
- Use `sudo` in application code
- Disable SSL/TLS verification in production code
- Force-push to `main` or `master`
- Store passwords in plaintext

## Security

- OWASP Top 10 awareness for all web-facing code
- Use `helmet` (JS) or equivalent security headers middleware
- Enable CORS only for specific origins, not `*` in production
- Prefer `argon2` or `bcrypt` for password hashing
- Keep dependencies updated; run `npm audit` / `pip audit` / `cargo audit` / `composer audit`
- PHP: never use `eval()`, `exec()`, or raw `$_GET`/`$_POST` without validation

## Environment

- Default editor: user preference (check `$EDITOR`)
- Firewall: `ufw` enabled — open only required ports
- Services managed via `systemd`
- Logs in `journalctl` or `/var/log/`
- SSH access only via key-based authentication
- **Virtualmin GPL** on port `10000` (HTTPS) — manages Apache/Nginx, MySQL/MariaDB, BIND DNS, Postfix, Dovecot
- Web document roots: `/home/<domain>/public_html/`
- PHP versions selectable per virtual server via Virtualmin
- SSL via Let's Encrypt auto-renewal through Virtualmin

## Architecture Notes

Document non-obvious decisions in each project's own `AGENT.md`:

```markdown
## Architecture Notes
- We use Redis for session storage because [reason]
- The event bus is chosen over direct HTTP calls because [reason]
```

Keep this section empty at the workspace level. Project-specific context belongs in project-level files.

---

*This file is version-controlled and reviewed like code. Keep it under 200 lines. If the agent ignores a rule, the file is too long — prune.*
