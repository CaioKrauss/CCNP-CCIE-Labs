# My Network Automation Notes

I started automating backups because I needed to compare the same routers across several labs. The tricky part was knowing whether I’d captured the entire response before moving on to the next command.

## Utility I already have

- [Cisco IOS console backup guide](backup-show-run-eve.md)
- [Python source](backup_show_run_eve.py)

The script connects to selected EVE-NG Telnet consoles, disables paging, runs `show running-config` and checks for an output terminator/prompt before saving. I review the resulting files before publishing them.

**Scope:** this script targets the original seven-router IOS multicast lab. It is **not** the IOS XR collector, and I have not used this file to validate NETCONF, RESTCONF or Ansible.

## What I plan to study

I still want to test YANG models, NETCONF/RESTCONF, Ansible and automated validation. Each future lab needs a real execution and captured result.

[My lab template](../LAB-TEMPLATE.md).

## LAB 30

[Python multirouter collector and health checks](LAB30-MULTIROUTER-COLLECTOR/README.md). Historic successful 4/4 result; contemporaneous raw output and the final corrected collector source are not stored in this folder.
