# BACKLOG

## Standardize executable CLI interfaces (BACKLOG)

### [ ] Clean up all the messy interfaces

    use_host_tools,
    dockerized_force_rebuild,
    dockerized_use_sudo,

- It's not clear how to do it, maybe pass a config?

### [ ] Improve / unify --rule, --skill, ...

- Move --skill and --topic from ./linters2/lint_cc.py to this parser hmarsele.add_rule_cli_arg(action_group)
- Merge rigrule into mdm

### [ ] Remove use_sudo

- use_sudo is a property of the machine
  - Make use_sudo = None and then deduce it from the config
