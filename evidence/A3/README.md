# A3 · Repository history

The audit freezes the code at v7-final. The client at v7-final changes only the import order relative to v7. Its capture script now checks the exact test IDs. The dates below are Git author times only. The original V0–V6 checkpoints are labelled “Lab reconstruction” in the original README. The tags were added locally on 22 December 2026. They label the commits, without certifying earlier work dates or authorship by any particular team member.

```sh
git log --format='%h %aI %an %D %s' --reverse v7-final
git log --reverse --format='%h %aI %an %s' v7-final
git for-each-ref --format='%(objectname:short) %(refname:short)' refs/tags
git diff stanford-starter v7-final -- project2
```

The first three outputs are git-log.txt, commits.txt and tags.txt. HEAD and remote decorations can change after capture. Later documentation and artwork commits are outside the code freeze. Use `git log --oneline --decorate` for the live repository.
