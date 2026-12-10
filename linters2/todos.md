# BACKLOG

## linters2/lint.py (BACKLOG)

### [ ] Find all the dangling links
> find . -type l ! -exec test -e {} \; -print

### [ ] Find the empty files

### [ ] Speed up linters2/cc_lint.py

linters2/cc_lint.py -i helpers/lib_tasks/test/test_lib_tasks_git.py --add_todos

Profile to understand what's happening
Bigger chunks?

# ICEBOX

## linters2/lint.py (ICEBOX)

### [ ] Get dockerized_ty to work

Use pyright in the linter and ty for speed

Add dockerized_ty
Get is_path and convert_all_paths_from_caller_to_callee_docker_path to pass

ty check --output-format concise --color never --exclude '**/outcomes/**' --exclude '**/test/**' helpers/* | grep unresolved-reference |

ty check --output-format concise --color never --exclude '**/outcomes/**' --exclude '**/test/**' helpers/* | grep unresolved-reference | cut -d' ' -f2- | tee cfile

### [ ] Add phases to linters

Deptry https://deptry.com/
https://github.com/jendrikseipp/vulture
