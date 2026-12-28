# Topic 1.3 — Linux for Engineers

**Module:** Python & Linux
**Level:** 1 — Data Foundations
**Member:** Deep Nikhil Raj

---

## What I Built

An idempotent Bash server setup script (`setup_server.sh`) that provisions a service directory, creates a dedicated non-login system user, locks down ownership and permissions, persists environment variables, and runs a basic server health check.

**File:** `setup_server.sh`

---

## Script Flow

```
Create directory structure → Create service user (if missing) → Set ownership & mode 750 → Export env vars → Run health check
```

---

## Steps Covered

| Step | Action | Target |
|------|--------|--------|
| 1 | Create application & log directories (`mkdir -p`) | `/tmp/myservice/logs` |
| 2 | Idempotently create system service user (`--no-create-home --shell /usr/sbin/nologin`) | `appservice` |
| 3 | Set ownership (`chown -R`) and lock permissions (`chmod 750`) | `/tmp/myservice`, `/tmp/myservice/logs` |
| 4 | Persist environment variables (`APP_HOME`, `APP_ENV`) | `/etc/profile.d/myservice.sh` |
| 5 | Health check: disk (`df -h /`), memory (`free -h`), top 5 processes by memory (`ps`) | stdout |

---

## Verification Results

Verified on **Ubuntu 26.04.1 LTS** (WSL 2):

- **Service user:** `uid=999(appservice) gid=986(appservice) groups=986(appservice)`
- **Directory permissions:** `drwxr-x--- 3 appservice appservice 60 Dec 28 08:44 /tmp/myservice`
- **Access restriction:** non-owner access to `/tmp/myservice/logs` returns `Permission denied`
- **Environment file (`/etc/profile.d/myservice.sh`):**
  ```bash
  export APP_HOME="/tmp/myservice"
  export APP_ENV="production"
  ```
- **Health check snapshot:**
  - Disk (`/`): `1.9G` used / `954G` available (`1%`)
  - Memory: `1.1Gi` used / `6.5Gi` available (`7.6Gi` total), Swap: `0B` used / `2.0Gi` total
  - Top 5 memory processes listed cleanly via `ps -eo pid,user,%mem,%cpu,comm --sort=-%mem | head -n 6`

---

## How to Run

1. Open a Linux or WSL 2 terminal in this folder:
   ```bash
   cd level-1-data-foundations/module-1-python-and-linux/1.3-linux-for-engineers
   ```
2. Make the script executable:
   ```bash
   chmod +x setup_server.sh
   ```
3. Run it with `sudo` (and optionally save an execution log):
   ```bash
   sudo ./setup_server.sh | tee execution.log
   ```
4. Re-run the command to verify idempotency (`User appservice already exists`).

---

## Tasks

- [x] Complete assignment
- [x] Add notes
- [x] Submit for review
