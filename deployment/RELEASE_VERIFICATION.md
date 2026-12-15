# Release verification

**Current status** · [15 December production results](../docs/FINAL_REPORT.md). The following dated observations describe earlier releases and retain their original counts.

## Historical record

Verified against the live PythonAnywhere deployment on 6 December 2026.
A fingerprint over 46 source and configuration files matched the hosting
filesystem. The CSS and JavaScript returned by the public site matched the
packaged assets byte for byte. The site's active WSGI file matched the output
of the included bootstrap script. The additional WSGI example resolves the
same project layout using the hosting account's home directory.

Documentation includes the results of the live deployment verification.
Django Admin assets are supplied by the Django dependency and copied by
`collectstatic`. Demo records are recreated by `python manage.py seed_demo`.
Production SQLite data, credentials, uploads and virtual environments are
excluded.
