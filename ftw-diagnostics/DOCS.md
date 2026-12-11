# FTW Diagnostics

Experimental local add-on. Do not start alongside another FTW instance.

Use the CTEK diagnostics artifact built from the synced FTW fork at
commit 1b0125687e615d240febb335b8e310a8a3b1fb1f. The Core package metadata
and this add-on pin both use v0.188.1-beta.1. Identify the diagnostic build
by its fork commit and workflow run, since that version is also used by
upstream. Check the package checksums before staging the files.
[Build and artifact](https://github.com/Heddan76/ftw/actions/runs/48621563871).
Extract its package files into a packages/ directory beside this Dockerfile.
Copy this entire directory to the Home Assistant local add-ons directory
(/addons/ftw-diagnostics). Refresh the add-on store and install the local app.
Keep the original app stopped with watchdog and start-on-boot disabled before
starting diagnostics. Take a backup first. Do not upload site data to GitHub.
Configuration transfer is a separate step; do not start control until verified.
