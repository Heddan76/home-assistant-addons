# FTW Diagnostics

Experimental local add-on. Do not start alongside another FTW instance.

Download the successful CTEK diagnostics build artifact from the FTW fork.
Extract its package files into a packages/ directory beside this Dockerfile.
Copy this entire directory to the Home Assistant local add-ons directory
(/addons/ftw-diagnostics). Refresh the add-on store and install the local app.
Keep the original app stopped with watchdog and start-on-boot disabled before
starting diagnostics. Take a backup first. Do not upload site data to GitHub.
Configuration transfer is a separate step; do not start control until verified.
