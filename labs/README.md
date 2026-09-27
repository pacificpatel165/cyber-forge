# Shared labs

Reusable lab assets: docker-compose files, vulnerable app configs, helper scripts. Each week's lab may reference these instead of duplicating them.

## Conventions
- Everything runs on a host-only / isolated network.
- Prefix throwaway containers with `cf-` (cyber-forge) so they are easy to spot and clean up.
- Never commit real secrets, keys, or capture files (see repo `.gitignore`).
