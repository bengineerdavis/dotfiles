#!/usr/bin/env bash
set -euo pipefail

# Resolve apps/<topic>/playbook.yaml relative to this script, not the
# caller's cwd — AGENTS.md § Commands documents the script as
# dotfiles/executable_run-role.sh, i.e. invoked from the repo root.
cd "$(dirname "$0")"

# Run a single topic's standalone role playbook.
# Usage: run-role.sh <topic> [install|provision|upgrade|remove|disable|enable]
#   run-role.sh docker install     # install just the docker topic
#   run-role.sh docker             # provision just the topic, and enable it
#   run-role.sh docker remove      # uninstall and stay uninstalled
#   run-role.sh docker disable     # same as remove, under its explicit name
#   run-role.sh docker enable      # re-enable and install
#   run-role.sh docker upgrade     # refresh; leaves the state alone
#
# install, provision, remove, disable and enable record the machine's topic
# state through topic-state (beside this script), so a later update.sh or
# parent playbook does not reverse the choice. upgrade never changes state:
# refreshing an installed topic must not resurrect one deliberately removed.
# The parent playbook's own `--tags remove` sweep does not write state either;
# only an explicit single-topic invocation does.
#
# Each topic is a standalone play at apps/<topic>/playbook.yaml (roles layout).
# We invoke it directly so --tags routes to the role's lifecycle tasks. The
# old run-role.yaml include-wrapper predates the roles migration and no longer
# works (a topic playbook is a play, not a task file).
#
# `-i localhost,` (trailing comma) is an inline host list, not an inventory
# file. ansible is mise-managed; `mise exec` guarantees it's on PATH.

topic="${1:-}"
if [ -z "$topic" ]; then
	echo "run-role.sh: usage: run-role.sh <topic> [install|provision|upgrade|remove|disable|enable]" >&2
	exit 2
fi

playbook="apps/${topic}/playbook.yaml"
if [ ! -f "$playbook" ]; then
	echo "run-role.sh: no such topic playbook: $playbook" >&2
	exit 1
fi

# topic-state carries chezmoi's executable_ prefix in the source tree and its
# deployed name beside this script; accept both so tests and the deployed tree
# agree.
state_cmd=""
for candidate in topic-state executable_topic-state; do
	if [ -f "$candidate" ]; then
		state_cmd="$PWD/$candidate"
		break
	fi
done
if [ -z "$state_cmd" ]; then
	echo "run-role.sh: topic-state is missing beside this script — run: chezmoi apply ~/dotfiles" >&2
	exit 1
fi

action="${2:-}"
state_action=""
run_tag="$action"
case "$action" in
remove | disable)
	state_action=disable
	run_tag=remove
	;;
install | enable)
	state_action=enable
	run_tag=install
	;;
provision)
	state_action=enable
	run_tag=provision
	;;
"")
	state_action=enable
	run_tag=""
	;;
*)
	# upgrade, and anything else, stays a pure tag pass-through.
	state_action=""
	run_tag="$action"
	;;
esac

# State first: a failed teardown still leaves the topic disabled, so the next
# provision cannot reinstall over a half-removed tree. Re-running remove is
# idempotent and finishes the cleanup.
if [ -n "$state_action" ]; then
	"$state_cmd" "$state_action" "$topic"
	if [ "$state_action" = disable ]; then
		echo "run-role.sh: $topic stays disabled on this machine; enable with: run-role.sh $topic enable" >&2
	fi
fi

if [ -n "$run_tag" ]; then
	mise exec -- ansible-playbook -vv -i localhost, "$playbook" --tags "$run_tag"
else
	mise exec -- ansible-playbook -vv -i localhost, "$playbook"
fi
