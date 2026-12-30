# Putting the full version on Railway

For the owner, on a phone or a laptop. Written 2026-12-28 from Railway's own pages, not tried on Railway. Button names may differ a little.

Before you start: this works once the demo and the ships are in the main version of the project.

1. Open railway.com and sign up **with GitHub** (the account that owns `parley`). No card is asked for: you get a 30-day trial with $5 of use.
2. Choose **New Project**, then **Deploy from GitHub repo**. If it asks, let Railway see the `parley` repository. Pick it and press **Deploy Now**. It finds the building instructions (`Dockerfile`) by itself.
3. Go back to the project's overview. Press Cmd+K on a laptop (or right-click the empty background; on a phone, look for a **Create** or **+** button) and choose **Volume**.
   Attach it to `parley` and type `/data` as the mount path. This is where games are kept. Without it everything still runs, but games are lost at every restart.
4. Open the `parley` box, then **Settings**, **Networking**, **Generate Domain**. That address is the link for your friends.
5. Open the address with `/villa/` behind it. **Try it alone, with simulated players** is the demo. The rest of that page is the real game.

Leave the number of copies ("replicas") at one, and add no other settings. The first build takes some minutes.

If Railway calls it a *limited* trial, its automatic check of the GitHub account did not pass. That limits what the server can reach, which this
game does not need. After 30 days: choose the Free plan ($0). Railway deletes a trial's disk 30 days after the trial has run out, so choose a plan before then if a game matters.

Sources: docs.railway.com/reference/pricing/free-trial, docs.railway.com/volumes, railway.com/guides/aspnet-core.
