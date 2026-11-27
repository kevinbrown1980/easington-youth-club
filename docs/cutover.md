# Cutover runbook

Local first, VPS only on the day. This is the checklist for moving
`easington.localhost` to the club's domain with the least risk.

## 1. Before the day

- Domain: `easingtonyouthclub.org.uk` pointed at the VPS (A record, plus
  `www` if wanted).
- A server with 4 GB RAM, 2 vCPU, Ubuntu 24.04, timezone `Europe/London`, and
  2 GB of swap.
- SMTP details for `hello@easingtonyouthclub.org.uk` (mailbox or relay).
- A copy of the latest local backup **and** the files, tested by restoring on a
  scratch site.
- The trustee-approved policies list, the real member CSV, and the opening
  balance figure.
- Decide the cutover window: a quiet weekday evening, site in maintenance for
  30–60 minutes.

## 2. Server baseline

```bash
sudo apt update && sudo apt upgrade -y
sudo adduser frappe
sudo usermod -aG sudo frappe
# log in as frappe from here
sudo apt install -y git python3-dev python3-venv python3-pip \
  mariadb-server mariadb-client redis-server nginx certbot python3-certbot-nginx \
  wkhtmltopdf xvfb libfontconfig1 fail2ban cron
```

MariaDB settings for a small charity site:

```ini
# /etc/mysql/mariadb.conf.d/99-club.cnf
[mysqld]
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci
innodb_buffer_pool_size = 1G
```

```bash
sudo mysql_secure_installation
sudo systemctl enable --now mariadb redis-server nginx
```

Install Node 20 and Yarn, then a bench:

```bash
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
sudo corepack enable
```

## 3. Bench and app

Use the same app versions as the local bench. The pinned versions matter more
than the bench layout.

```bash
cd /home/frappe
bench init --frappe-branch version-16 frappe-bench
cd frappe-bench
bench get-app /path/to/easington_youth_club
bench new-site easingtonyouthclub.org.uk \
  --admin-password 'a-long-random-password' \
  --mariadb-root-password '<root password>'
bench --site easingtonyouthclub.org.uk install-app easington_youth_club
```

Restore the local data over the new site:

```bash
bench --site easingtonyouthclub.org.uk restore \
  /path/to/database.sql.gz \
  --with-public-files /path/to/files.tar \
  --with-private-files /path/to/private-files.tar
bench --site easingtonyouthclub.org.uk migrate
bench build --app easington_youth_club
bench --site easingtonyouthclub.org.uk clear-cache
```

Check the private files arrived: member and volunteer photos must still load,
and `/private/files` must not be publicly readable.

## 4. Production serving

```bash
sudo bench setup production frappe
sudo bench setup nginx
sudo certbot --nginx -d easingtonyouthclub.org.uk -d www.easingtonyouthclub.org.uk
```

Set in `sites/easingtonyouthclub.org.uk/site_config.json`:

```json
{
  "developer_mode": 0,
  "maintenance_mode": 0,
  "pause_scheduler": 0,
  "host_name": "https://easingtonyouthclub.org.uk"
}
```

```bash
bench --site easingtonyouthclub.org.uk clear-cache
sudo systemctl reload nginx
```

## 5. Email

Add an Email Account in Desk (or `site_config.json` mail settings) for
`hello@easingtonyouthclub.org.uk`. Send a test from **Desk → Email Account →
Send test email**. Enquiries must arrive, and password resets must leave the
server.

## 6. Backups

Nightly, with files, kept off the server:

```bash
# crontab -e for frappe
15 2 * * * cd /home/frappe/frappe-bench && \
  bench --site easingtonyouthclub.org.uk backup --with-files >> logs/backup.log 2>&1
30 2 * * * rclone copy /home/frappe/frappe-bench/sites/easingtonyouthclub.org.uk/private/backups \
  remote:eyc-backups >> logs/backup-copy.log 2>&1
```

Rules:

- Keep 14 daily, 8 weekly and 12 monthly copies.
- Test a restore into a scratch site once a quarter. An untested backup is a
  hope, not a backup.
- The private files archive contains medical notes and photos: encrypt the
  offsite copy.

## 7. Cutover day

1. **Freeze** the old site / stop editing. Take a final local backup with files.
2. Copy the backup to the VPS and restore as in section 3.
3. Run `migrate`, `build`, `clear-cache`.
4. Point DNS at the VPS. Wait for TTL.
5. Issue the certificate; confirm HTTPS redirects.
6. Turn maintenance mode **off**.
7. Smoke test as each role:
   - Trustee: sign in, open Governance, see the board pack, approve nothing by
     accident.
   - Leader: open the register, add a member, mark present/late, save; confirm
     no Money/Governance items in the rail.
   - Treasurer: record a 1p entry with a receipt, bank it, reconcile and
     reopen the month, then remove the test rows.
   - Website editor: publish and hide a news item; check it appears on /news.
   - DSL: open a member's Medical tab; confirm a leader cannot.
   - Photo upload: add a member photo, check it appears in the list and on the
     register, and that the file URL is `/private/files/...`.
8. Send the trustees their logins and a one-page "what changed" note.

## 8. Rollback

Keep the old site and DNS TTL low until the smoke tests pass. If the cutover
fails:

- Point DNS back to the old site.
- Leave the new site in maintenance; do not edit either side until the cause is
  understood.
- The local bench remains the source of truth until the VPS is signed off.

## 9. Hardening

- `developer_mode: 0`, no `bench start` in production.
- Long unique admin password, 2FA for trustees and the treasurer.
- Fail2ban for SSH and the login page; firewall allows 22, 80, 443 only.
- Remove the `Administrator` password from any notes; use named accounts.
- Least privilege: give each person one login with the roles in
  `docs/roles.md`, not a shared account.
- `bench --site ... set-config -p` for secrets, never in git.
