# Git Basics

Git is a version control system. It records the history of a project, so you can see what changed, when, and why. You can also go back to an earlier state if a change breaks something.

## Repositories and commits

A Git repository is a folder that Git tracks. You create one with `git init`. A commit is a saved snapshot of your files, together with a short message. Good commit messages explain why the change was made, not only what changed.

The working tree is the folder with your current files. The staging area is the list of changes that will go into the next commit. `git add` puts changes into the staging area, and `git commit` saves them.

## Branches

A branch is a moving pointer to a commit. The main branch is the default line of work. You create a new branch with `git switch -c feature/login` to work on a feature without touching main. When the feature is ready, you merge the branch back into main.

A merge combines the history of two branches. Most merges create a merge commit with two parents. If both branches changed the same lines, Git stops and reports a conflict. You resolve the conflict by editing the file, then you run `git add` and `git commit`.

A rebase is another way to combine branches. It moves your commits on top of the latest main, which keeps the history linear. Do not rebase commits that other people already pulled.

## Remotes and pull requests

A remote is a copy of the repository on another server, usually called origin. `git push` uploads your commits to the remote. `git pull` downloads new commits and merges them into your branch.

On hosting sites such as GitHub, teams work with pull requests. A pull request asks to merge one branch into another. Other people review the changes, discuss them in comments, and approve them before the merge. Small pull requests with one clear purpose get reviewed faster.
