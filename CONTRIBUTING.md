# Working together

Repository [MinionHaoyu/Ole](https://github.com/MinionHaoyu/Ole) · Integration branch `main`

## First contribution

After the initial documents land on main, clone the repository on each contributor's computer. The boxing contributor needs write access to push a branch directly. A fork and pull request also work.

1. Start from an up-to-date main. Use a focused branch such as `boxing/data-audit` or `football/cohort-filters`.
2. Keep each commit focused on one reviewable change. Stage only intended files. Exclude API keys, local environments, database caches and unlicensed data.
3. Push the branch and open a pull request into main. Haoyu reviews and merges. Keep shared changes separate when possible.
4. After merging, update local main before starting the next branch.

## Pull request notes

- What question does this change answer? What files and data sources changed?
- How can the reviewer reproduce the result? Include a filter selection and expected output for interactive work.
- Which checks passed? List missing tests, coverage gaps and new dependencies. Include a screenshot for layout changes.
- Does integration require a new route, callback, table or shared style? Flag this for Haoyu.

For a conflict in shared files, preserve both contributors' work and resolve it with Haoyu. Verify navigation and both sport pages before merging a shared change.
