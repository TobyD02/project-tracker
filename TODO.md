# TODO

## Day 1 - Jan 13

Have auth setup for github api. Have a script that clones a repo (deep clone takes a while for big repos), finds all
currently existing todos in files (very quick) and then finds when and who added the todo (slow).

Now need to figure out what the process for a single project should be. I think for tracking a new project this is a
good method - but I need something more robust for staying up to date.

My first thought is to use the github events API. This will show all commits/events in the past 30 days. Once a project
has begun being tracked I can setup an event to check the events api endpoint every minute or so (endpoint allows 304
response if unchanged since last request) to check for new commits. Then when a new commit is found, check if it
includes a patch, and if it does check if that patch includes the addition or removal of a TODO.

Also need to consider how to handle multiple branches. This will likely be a frontend display issue mostly - but
currently I dont know if the script is finding all todos from all branches or just the current (i would image just the
default/current branch). This may also be an issue for events - depending on whether or not it shows (and specifies)
branches.

Need to consider that stack setup - and make sure to keep it simple. Current first thoughts:

- sqlite (may need a dedicated db if multiple processes are accessing - however should be able to just be read only) for
  storage (makes sense - easy to setup - lightweight)
    - Keep track of projects, their todos, when they were added etc... and when they were last checked (with some hash
      of the response)
- python backend - might be a good opportunity to learn how to use celery - maybe using redis as a broker since its lightweight.
- Keep frontend as vanilla as possible. Ideally keep it as jinja templates with javascript just for animations + interactions.
  - Data should come from populating the templates not from js fetch calls.