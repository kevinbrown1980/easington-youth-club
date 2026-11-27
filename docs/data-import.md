# Loading the club's real data

The app imports members from a CSV. Nothing is invented: if a column is blank,
the field is left blank. Rows with the same first name, last name and date of
birth as an existing member are skipped, so the same file can be run twice
without creating duplicates.

## Members

Open **Members → Import**, paste the CSV (or choose the file) and press
**Import members**. The first line is the header.

| Column | Required | Notes |
| --- | --- | --- |
| `first_name` | yes | |
| `last_name` | yes | |
| `date_of_birth` | yes | `YYYY-MM-DD` |
| `status` | no | `Active` (default), `Waiting List`, `Enquiry`, `Left` |
| `join_date` | no | `YYYY-MM-DD`, defaults to today |
| `school` | no | |
| `address` | no | one cell, quotes if it contains commas |
| `postcode` | no | |
| `guardian_name` | no | creates or reuses a Guardian |
| `guardian_relationship` | no | `Parent` (default), `Mother`, `Father`, `Carer`… |
| `guardian_mobile` | no | |
| `guardian_email` | no | |
| `consent_photo` | no | `yes` records Photography & Video consent |
| `consent_medical` | no | `yes` records Medical & Emergency consent |
| `consent_data` | no | `yes` records Data Processing consent |
| `notes` | no | |

Example:

```csv
first_name,last_name,date_of_birth,status,join_date,school,guardian_name,guardian_relationship,guardian_mobile,guardian_email,consent_photo,consent_medical,consent_data
Alfie,Wright,2016-03-14,Active,2026-09-02,Easington Primary School,Sarah Wright,Mother,07700 900101,sarah@example.com,yes,yes,yes
```

Consents are recorded against the guardian named in the row, dated the day of
import. Add the signed paper afterwards if you have it.

## Volunteers

Volunteers are added one at a time in **Compliance** (or in Desk) because DBS
and training records need care. Import them after the member list is in.

## Opening balance

In **Money → Cashbook**, the treasurer presses **Opening balance** and records
what the club already holds on the day it moves onto the app. This posts one
`Opening balance carried forward` income entry and creates an `Opening balance`
category. It can only be done once; later corrections are ordinary cashbook
entries.

## Photos

Photos are uploaded inside the app and stored as **private files**. They are
never rendered on the website. The photography consent is still recorded
separately — a photo in the app is for identification, not publication.

## Suggested order

1. Create users and roles (`docs/roles.md`).
2. Import members and guardians.
3. Add volunteers, DBS checks and training.
4. Record the opening balance.
5. Add the current sessions, or simply start the next one from the register.
6. Publish the policies the trustees have approved.
