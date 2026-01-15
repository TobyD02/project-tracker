# TODO

# Day 3 - Jan 15

Had an epiphone last night - theres literally no need to clone the repo at full depth and look through git blame, etc...
Just clone the repo and find TODO's - mark them when they are discovered not created. This is massively quicker.

I've added postgres, so now when a repo is cloned it is added to the database. The plan is:

1. Repo is added and initially indexed. (need to make note of the commit i am checking)
    - Perform the same for every branch as well
2. Intermittently check for new commits.
3. When a new event is found - see if the patch overlaps any todos (will have to check all branches)
    - if it does then see if they still exist (substring lookup) - keep/remove them
    - then, check to see if any new todos were added.
    - This commit hash then becomes the last checked commit for this branch
4. On container startup (for github worker) - if a repo is already in the database then instead find the most recent
   commit (for each branch - if each branch still exists)
    - If the commit is the same then skip indexing.
    - If the commit is different, then use API to compare the difference between commits and correct stored todos.

**SO**

- Need to index, store and check branches for each repo
- Need to cross reference found commits with stored todos (and add new todos)
- Need to modify system so that repo is only cloned for initial indexing - and compares commits for subsequent indexing.

#### Day 3 - Evening

Came up with a solution for updating repos - but it hasnt been tested. Essentially, each time the chosen repo is
updated, it is recloned, then:

- I get a list of all existing branches, and compare it with the ones i have stored. If one has been removed then i
  remove mine.
- Then for each remaining branch, i check if i am storing a branch under the same name.
    - I iam, i check if the commit hash is the same.
    - If the commit hash is the same, i ignore it and move on.
    - If the commit hash is different, i delete all todos under that branch, and re-index them.

This is by no means optimal, but should work. I've been testing with facebook/react. Initial indexing took 400 seconds (
very long, but there are almost a thousand branches and a lot of files - so this seems reasonable). Then checking each
branch subsequently (with no changes happening on any of them) took consistently less than 10 seconds.

Practically (for my own projects) - this process will be essentially instant - as they will be nowhere near the size of
the react repo. I really need to test that this works (perhaps with this repo or with some other testing repo):
- Test changes across multiple branches.
- It may be easier to test with a simple GUI setup. 

Assuming all is working (or i can get it working), i can put a pin in this part of the project and move onto the frontend. There are some extra backend features i could add as well (such as notes, custom todos (that are not embedded in the code), charts?, etc...).
- If i want to add charts, i might want to collect extra statistics/data when updating the repo (commits made? contributers? etc...)
  - Avoid this until i have a basic working MVP with current setup.

## Day 2 - Jan 14

Didn't really do much today - wasn't feeling it.

Setup some basic backend - got a python worker container running celery that will run the github script from the
previous day (i.e. clone the repo, find todos and blame). Not optimised whatsoever - but it works and that's all that
matters.

Still need to check if it works across branches - and if not then this probably needs to be a subsequent task.

Also need to setup a database for each project. Im thinking that the todo tracking from within the project will be only
a small part of the project tracker. The other python container (the API) will be responsible for starting tracking of
repositories. It will be able to track custom todos, notes, etc... Github todos can just be cached in redis, and
replaced when a new event is found (since i am re-indexing the entire repo)

- In writeup - should probably mention this issue and plan for future improvements. - however new commits and todos
  should be fairly infrequent so its not a crazy big issue. Just not very scalable. I think on a day where i am spending
  more time on this project it may be worth looking into using the commits api endpoint instead.

Might be an opportunity to check out nicegui (python gui framework) - depending on what frontend features I want.

- Frontend will probably be some simple dashboard showing all tracked projects. Clicking on a project will show all
  project related information
    - Speaking of - should probably track more than just todos - gathering more information would also make the tedious
      cloning and indexing more worth it.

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
- python backend - might be a good opportunity to learn how to use celery - maybe using redis as a broker since its
  lightweight.
- Keep frontend as vanilla as possible. Ideally keep it as jinja templates with javascript just for animations +
  interactions.
    - Data should come from populating the templates not from js fetch calls.