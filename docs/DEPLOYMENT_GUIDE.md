# PythonAnywhere deployment

**Existing deployment** · [Live application](https://fidan.pythonanywhere.com/) · [Release evidence](FINAL_REPORT.md). PR #2 and migration 0004 are live. Use [the backup and release procedure](DATABASE.md) for updates. Provisioning below is only for a new installation.

The release report records the latest deployment. The free account supports one web app on a provider hostname, with a monthly renewal and 512 MiB total disk quota shared by source, environment, SQLite and uploads. SQLite fits a small supervised demonstration. Use the account dashboard to track expiry and disk usage.

## Provisioning

1. In the Web dashboard, add a web app using **Manual configuration** and **Python 3.12**. Use the free provider hostname shown in the dashboard.
2. Upload the source ZIP and extract the project in the account home directory. In the provider Bash console, run `sh deployment/prepare-pythonanywhere.sh USERNAME.pythonanywhere.com` from the project directory. Use the exact hostname, including `eu` for EU accounts when applicable.
3. In the Web dashboard, set the virtualenv to the path printed by the script. Replace the provider-generated WSGI file contents with the generated WSGI template.
4. Map `/static/` to the printed static directory. Keep uploads unmapped so every download passes through Django authorization. Enable **Force HTTPS** and reload the app.
5. Create a staff owner account with `~/.studyhub-venv/bin/python manage.py createsuperuser --settings=config.pythonanywhere`. Keep its password private.
6. Open the public HTTPS site from a separate signed-out browser session. Check HTTP redirects to HTTPS, CSS and JavaScript return 200, and submission, approval, download and quiz state persist after reload. Remove temporary test accounts and data after the smoke test.

The bootstrap script applies migrations, loads the original demo content and keeps its generated secret, database and uploads under `~/.studyhub`. Later source updates should preserve that directory. Before applying schema changes, back up SQLite with its backup API and copy the media directory to private storage. A backup containing uploads or accounts belongs outside the source ZIP.

Django's deployment checker can flag HTTPS redirection because PythonAnywhere enforces it at the edge, and flags that the site does not opt into HSTS preload or subdomain coverage. Verify the edge redirect on the actual hostname. Do not use the Docker development setup for the public service.

## Links

- [Deploy an existing Django app](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/)
- [Free account features and expiry](https://help.pythonanywhere.com/pages/FreeAccountsFeatures/)
- [Persistent disk and quotas](https://help.pythonanywhere.com/pages/DiskQuota/)
- [Enable Force HTTPS](https://help.pythonanywhere.com/pages/ForcingHTTPS/)

## Updating an existing instance

Keep a restricted-access backup of the SQLite database (with the SQLite backup API), media and active WSGI file. Stage the verified Git revision separately and run Django checks and migration planning before switching the app. Apply migrations to the persistent SQLite database and run the idempotent seed command. Retain the old source until the new release passes public checks. If app startup fails after an additive migration, switch back to the prior source and reload. Restore database files only when necessary and after preserving changes made since the snapshot.
