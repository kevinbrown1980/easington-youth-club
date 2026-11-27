# Roles

The app reads its navigation and buttons from Frappe permissions, not from a
hard-coded role list. The table below is therefore the expected shape of the
club's DocPerms; the automated check is the source of truth.

Run it with:

```bash
cd ~/pilot/benches/bench/sites
../env/bin/python -m frappe.utils.bench_helper frappe --site easington.localhost \
  execute easington_youth_club.audit.run
```

## What each role gets

| Role | Home | Register | Members | Money | Compliance | Governance | Website |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Club Manager | yes | run | add/edit | read | read | read | read |
| Trustee | yes | read | read | read | read | draft/approve | read |
| Management Committee | yes | no | read | no | read | draft/submit | read + events |
| Youth Club Leader | yes | run | read | no | no | no | no |
| Treasurer | yes | read | no | run | no | no\* | no |
| Designated Safeguarding Lead | yes | no | read | no | run | read | no |
| Trustee Safeguarding Lead | yes | read | read + medical | read | read | draft/approve | read |
| Website Editor | yes | no | no | no | no | no | news + events |

\* **Officer roles are additive.** In a CIO the treasurer is a trustee. Give the
treasurer login both `Treasurer` and `Trustee`, otherwise they can keep the
books but cannot see the board papers. The same applies to a safeguarding lead
who sits on the board: `Trustee Safeguarding Lead` plus `Trustee`.

## Rules the audit enforces

- A leader can run a register and read members, but cannot add members, see the
  cashbook, or read medical notes.
- Committee can write and submit policy but cannot approve it.
- Trustees can approve, but the author of a policy is never offered **Approve**.
- The treasurer can create cashbook entries, bank deposits and month ends.
- The DSL and trustee safeguarding lead can read and write medical records.
- Website editors can publish news and Club Events, but not see members or money.

## Demo accounts

On a development site, `easington_youth_club.setup.seed_test_users` ensures the
four sign-ins used by the audit exist and links Priya Shah to the treasurer
login. Never run that on the production site — create named accounts instead.

On this bench the audit passes **37/37**.

## Data to check before go-live

1. Every trustee should have both `Trustee` and any officer role they hold.
2. Link each `Trustee` record to its `User` so the owner dropdowns are useful.
3. A treasurer without `Trustee` is a data gap, not a code gap.
