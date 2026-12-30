#!/bin/sh
# Keep one issue per scheduled workflow while main is red: sh ci/red_main_issue.sh WORKFLOW.yml "RESULT..."
# RESULT is the result of each job: success, skipped, failure or cancelled. Any failure or cancelled result opens the
# issue or adds a comment to it, with the commits since the last green run on main; an all-green run closes it. A run
# whose jobs were all skipped changes nothing.
set -eu
[ $# = 2 ] || { echo "usage: red_main_issue.sh WORKFLOW.yml RESULTS" >&2; exit 2; }
workflow=$1
verdict=skipped
for result in $2; do
	case $result in
	success) [ "$verdict" = red ] || verdict=green ;;
	skipped) ;;
	*) verdict=red ;;
	esac
done
title="main is red: $workflow"
repo=$GITHUB_REPOSITORY
run="$GITHUB_SERVER_URL/$repo/actions/runs/$GITHUB_RUN_ID"
issue=$(gh api --paginate "repos/$repo/issues?state=open&creator=github-actions%5Bbot%5D&per_page=100" \
	--jq ".[] | select(.pull_request == null and .title == \"$title\") | .number" | head -n 1)
case $verdict in
green)
	[ -n "$issue" ] || exit 0
	gh api "repos/$repo/issues/$issue/comments" -f body="Green again at $GITHUB_SHA: $run" >/dev/null
	gh api -X PATCH "repos/$repo/issues/$issue" -f state=closed >/dev/null
	echo "closed issue $issue"
	;;
red)
	last=$(gh api "repos/$repo/actions/workflows/$workflow/runs?branch=main&status=success&per_page=1" \
		--jq '.workflow_runs[0].head_sha // ""')
	commits="No earlier green run."
	if [ -n "$last" ]; then
		commits=$(gh api "repos/$repo/compare/$last...$GITHUB_SHA" \
			--jq '.commits | map(select(.parents | length > 1)) | .[-50:] | map("- " + .sha[0:9] + " " + (.commit.message | split("\n")[0])) | join("\n")')
		commits="Merges since the last green run ($last):
$commits"
	fi
	body="Red at $GITHUB_SHA: $run

$commits"
	if [ -n "$issue" ]; then
		gh api "repos/$repo/issues/$issue/comments" -f body="$body" >/dev/null
		echo "commented on issue $issue"
	else
		gh api "repos/$repo/issues" -f title="$title" -f body="$body" --jq '"opened issue \(.number)"'
	fi
	;;
esac
