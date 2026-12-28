# Unity setup and the first-hour proof (Mac edition)

For the owner, who is new to Unity and has an M4 Mac mini and a Meta Quest, no Windows
PC. Plain steps, in order.

**Status of this file.** It was rewritten on 2026-12-18 from web research (sources with
dates are listed at the end). It is **still untested on the machine**: nobody has opened
this project in Unity yet. Anything marked **[UNSURE]** was not verified. If a screen
looks different from what is written here, trust the screen and tell the chat what you
saw.

The point of the first hour is to find out cheaply whether the plan works. There are
four small tests (0 to 3), each ending in a clear pass or fail. Do them before anything
else is built.

---

## 1. Accounts (do this first)

1. **VRChat account, made on the website.** Go to vrchat.com and make an account there.
   An account made only through Steam or Meta can never upload worlds. If you only have
   one of those, make a website account and link it.
2. **Trust rank.** Uploading needs the trust rank **"New User"** or higher. The rank
   rises with time spent in VRChat. The SDK tells you if yours is too low. Building and
   testing locally works without it. **Play VRChat on your Quest for a few hours now**
   so the rank is ready when you want to upload.
3. **Unity account.** Make a free Unity account (Personal licence). You do this inside
   Unity Hub in section 2.

## 2. Install on the Mac

VRChat's own tool for this (the Creator Companion, "VCC") does not run on macOS. We use
a community replacement called **ALCOM**.

1. **Unity Hub.** Download it from unity.com and install it. Sign in with your Unity
   account and choose the free Personal licence.
2. **Unity 2022.3.22f1, exactly.** This is the version VRChat pins. The SDK (release
   3.10.6) still uses Unity 2022 and VRChat says **do not upgrade to Unity 6**.
   - Get it from Unity's **download archive** (search "Unity download archive", pick
     2022.x, find 2022.3.22f1). The "Install" button there opens Unity Hub through a
     `unityhub://` link. If nothing happens, open Unity Hub first and try again.
   - **Modules** (tick these when Hub asks): **Android Build Support** with both
     sub-items (**OpenJDK** and **Android SDK & NDK Tools**). **Windows Build Support
     (Mono)** is optional.
   - Unity may warn that this version is outdated or security-flagged (there is a
     forum discussion of a patch for CVE-2025-59489). **Follow VRChat's pinned version
     anyway** and tell the chat what the screen said.
3. **Apple Silicon or Intel?** Your M4 is Apple Silicon. **[UNSURE]** The sources
   disagree:
   - A forum thread from Sept 2026 says the SDK-compatible editor is **Intel-only**, so
     it runs under **Rosetta 2** on your Mac.
   - One blog (June 2026) says the Apple Silicon editor is now fine, and other sources
     hint the same.
   - What to do: in Unity Hub, look at what it offers for 2022.3.22f1. **Prefer the
     Apple Silicon editor if it is offered, otherwise take the Intel one.** Tell the chat
     which one you got.
   - If Hub or the Intel editor asks for Rosetta, open **Terminal** (Cmd+Space, type
     Terminal, Enter) and run:
     `softwareupdate --install-rosetta --agree-to-license`
   - Rosetta may be removed from a future macOS (commenters say around macOS 28), which
     is why the cloud fallback in section 7 matters.
4. **Install ALCOM.** Either download the `.dmg` (universal, works on Apple Silicon)
   from vrc-get.anatawa12.com/alcom (version 1.1.10 seen on 2026-12-18) and drag it to
   Applications, or in Terminal: `brew install --cask alcom` (needs Homebrew).
5. **Create the project.** In ALCOM: *Create New Project* → template **VRChat World**
   → name it `ParleyWorld` → pick a folder → Create. ALCOM downloads the SDK.
6. **Check the packages.** In ALCOM, open the project's *Manage* page. You should see
   **VRChat SDK - Worlds** and **VRChat SDK - Base**. UdonSharp is included in the
   current Worlds SDK. **[UNSURE]** If ALCOM offers UdonSharp as a separate package, add
   it. Older guides say to install it separately.
7. **Known crash on Apple Silicon.** If Unity crashes right when it launches, with a
   message like `mprotect returned EACCES` or a SIGILL, there is a known fix (forum
   thread from June 2025):
   1. In ALCOM go to *Packages → Repositories → Add Repository* and add
      `https://vpm.anatawa12.com/add-repo` (that URL is from the forum post).
   2. Open the project in ALCOM and add the package **"Harmony Patches for Apple
      Silicon (native & Rosetta)"**.
   3. Open the project again.
8. **Open the project** from ALCOM (*Open Unity*). The first open takes several minutes.
   When Unity is up you should see a menu entry **VRChat SDK** at the top. If you do
   not, the SDK did not install; tell the chat.
9. **Do not switch to Android yet.** Do Test 0 and the Mac tests first. The Quest comes
   in Test 2.

Metal (the Mac graphics system) lacks geometry shaders and tessellation. That does not
matter for us: the board is flat.

## 3. Import the engine

1. In the Unity window, bottom panel **Project**: right-click `Assets` →
   *Create → Folder*, name it `Parley`; inside it another folder `Engine`.
2. On your Mac, take the files from `engine/Parley.Engine/` of this repository: all the
   `*.cs` files:
   Adjudicator, Announcement, BoardState, Dice, GameCodec, GameFlow, GameHistory,
   MapData, NetNode, OptionGenerator, OrderSeal, PositionDiff, PurseRules, Ruleset, StandardRules,
   Visibility. **Do not copy** the `Shim` folder or the `.csproj` file; they are only
   for the normal .NET build and will cause errors in Unity.
3. Drag them into `Assets/Parley/Engine` in the Project panel. Unity then compiles.
   Watch the small spinner at the bottom right.
4. Open the **Console** (menu *Window → General → Console*). With UdonSharp, each
   engine file ending in `: UdonSharpBehaviour` (and `NetNode.cs`, which has
   `using UdonSharp;`) also needs a companion "program asset" that Unity makes
   automatically. **[UNSURE]** In some SDK versions you must click each script and press
   *Create Udon Sharp Program Asset*, or it says so in the Inspector. Do it if offered.
5. **Likely errors, and what to do.** I expect a short round of small ones (the engine
   was never compiled against UdonSharp). Most probable:
   - "`X` is not exposed to Udon" / "method not supported": usually a string or
     `Math` call Udon does not offer (candidates: `Split`, `Substring`, `IndexOf`,
     `LastIndexOf`, `Trim`, `ToLower`, `Replace`).
   - UdonSharp complaints about `const`, array handling or `public` fields shared
     between classes.
   - "namespace `Parley`" or `using` lines Udon rejects.
   - Missing-type errors: you copied only some files. Copy all of them.
6. **How to report errors.** In the Console, click an error; the text at the bottom
   of the Console is the full message. Click in that lower text area, press **Cmd+A**
   then **Cmd+C** (or right-click a line → *Copy*) and paste it into a chat session,
   together with which test you were on. Paste **all** red lines, not a summary. A chat
   can usually fix them in one round. Warnings (yellow) can be ignored.

---

## 4. The first-hour proof

### Test 0: does the project open, compile and upload from the Mac?

**What to do:** section 2 (install and open the project), then section 5 up to and
including the first private upload of the empty starter scene. You do not need the
engine for this test.

- **Pass:** Unity opens the project without crashing, the **VRChat SDK** menu is there,
  the project compiles with no red errors, and the SDK panel can log in and upload.
  (If upload is refused only because of your trust rank, that is not a fail; play more
  VRChat and retry.)
- **Fail:** Unity won't open the project, crashes, or the SDK menu or upload fails on
  the Mac **and the Harmony patch (section 2, step 7) doesn't fix it.** Then **stop and
  go to the cloud fallback (section 7).** Send the chat the exact message and your Unity
  version (and whether it is the Intel or Apple Silicon editor).

### Test 1: does the engine compile under UdonSharp?

**What to do:** section 3 above. Nothing else to build.

- **Pass:** the Console has no red errors mentioning files in `Assets/Parley/Engine`,
  after a fresh compile (menu *Assets → Reimport All* if unsure).
- **Fail:** red errors remain after the chat's fixes, or one of them is an
  UdonSharp limit that cannot be worked around (a rule in the engine needing a
  feature Udon lacks). Send the full text. A stuck one goes to a stronger model.

### Test 2: speed on a Quest (map load and one phase)

**Why:** every device loads the map and resolves every phase. If this takes seconds,
the design must spread the work over several frames. It is expected to be tens of
milliseconds for a phase and more for loading the map.

**Prepare the map text.** On your Mac, in the repository, run
`./scripts/fetch-reference-maps.sh` (README step 2). That creates
`maps-local/standard.pmap`. Copy the file into Unity as
`Assets/Parley/Maps/standard.pmap.txt` (rename so Unity treats it as a text asset;
**[UNSURE]** Unity only imports `.txt` as text, so the `.txt` ending is on purpose).

**Build the scene:**
1. *File → New Scene* (or use the one in the project), save it as
   `Assets/Parley/Proof.unity`.
2. *GameObject → Create Empty*, name it `Engine`. With it selected, in the Inspector
   press *Add Component* and add **MapData**, **BoardState**, **Adjudicator** (these are the
   engine scripts you imported). Add them all on this one object.
3. *GameObject → Create Empty*, name it `Timing`. Add a new UdonSharp script to it:
   in the Project panel right-click *Create → UdonSharp C# Script*, name it
   `TimingTest`, paste the code below, drag the script onto `Timing`.
4. In the Inspector on `Timing`, fill the fields: drag `Engine` onto `Map`, `State`
   and `Adj`... **each field needs the component, not the object**: drag the object
   `Engine` onto the field; Unity picks the right component. Drag the text asset
   `standard.pmap.txt` onto `MapText`.
5. Add a UI button or interact trigger so something starts it; simplest: the script
   below runs on `Start`, so just enter Play mode.

> **Untested; fix with a chat if it doesn't compile.** Field names of the engine
> classes (`Load`, `Init`, `SetupStart`, `Resolve`, `SetHold`) come from the engine
> source; the VRChat/Unity parts (`Time`, `Debug.Log`) are the likely trouble.

```csharp
using UdonSharp;
using UnityEngine;

public class TimingTest : UdonSharpBehaviour
{
    public MapData Map;
    public BoardState State;
    public Adjudicator Adj;
    public TextAsset MapText;

    void Start()
    {
        float t0 = Time.realtimeSinceStartup;
        bool ok = Map.Load(MapText.text);
        float t1 = Time.realtimeSinceStartup;
        if (!ok) { Debug.Log("PARLEY map load FAILED: " + Map.error); return; }

        State.Init(Map);
        State.SetupStart(Map);
        Adj.Init(Map);
        float t2 = Time.realtimeSinceStartup;

        // One movement phase where every unit holds.
        Adj.ClearOrders();
        for (int u = 0; u < State.unitCount; u++) Adj.SetHold(u);
        Adj.Resolve(State);
        float t3 = Time.realtimeSinceStartup;

        Debug.Log("PARLEY timing: load map " + ((t1 - t0) * 1000f) + " ms, setup "
            + ((t2 - t1) * 1000f) + " ms, resolve one phase " + ((t3 - t2) * 1000f)
            + " ms, units " + State.unitCount);
    }
}
```

**Run it on the Mac first** (press Play in Unity, read the Console: look for the line
starting `PARLEY timing`). The Mac numbers are not Quest numbers; they only prove the
script runs. Then on the **Quest**: see section 5 for how to get it onto the headset,
and read the log (see "Reading the log on Quest" below).

- **Pass:** map load under about 500 ms **and** one phase under about 200 ms on Quest.
  (A single hitch like that is fine at the end of a phase.)
- **Soft fail:** map load 0.5 to 5 s, or phase 0.2 to 1 s. The plan still works but the
  load or phase must be spread over frames; tell the chat the numbers.
- **Hard fail:** the map does not load (`FAILED` message; copy it), or either takes
  more than about 5 s, or the Quest freezes or kicks you out of the world.

**Reading the log on Quest. [UNSURE]** Two ways. (a) With the headset on a USB cable
to the Mac, run `adb logcat` in Terminal and look for lines with `PARLEY` (needs Quest
developer mode and USB debugging, see section 5; `adb` comes with the Android modules
from section 2). (b) No cable: add a `TextMeshPro` text object in the scene and have
the script also write the result into its `text` field (ask the chat: "show TimingTest
output on a world-space text"), then read it on the headset. Option (b) is the easier
one.

### Test 3: one synced string, including for a late joiner

**Why:** the whole design (sealed orders, host handover, saves) rests on manual-sync
strings arriving at everyone, and at players who join afterwards.

**Build:**
1. *GameObject → 3D Object → Cube*, name it `SyncBox` (a cube, so players can click it:
   the `Interact` event needs a collider). Create the UdonSharp script `SyncTest`
   (code below) and add it to the cube.
2. **Set it to Manual sync:** the script below declares Manual with
   `[UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]`; also check in the Inspector
   (**[UNSURE]** where it is shown) that the sync method reads Manual.
3. (Nothing else to wire for clicking.)
4. Add *GameObject → UI → Text - TextMeshPro* (or a 3D text) named `ShowText` and
   drag it into `SyncTest`'s `Show` field. (Unity may ask to import "TMP Essentials":
   say yes.)

> **Untested; fix with a chat if it doesn't compile.**

```csharp
using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.Udon;
using TMPro;

[UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
public class SyncTest : UdonSharpBehaviour
{
    public TextMeshPro Show;

    [UdonSynced] private string message = "";
    private int counter = 0;

    public override void Interact()
    {
        // Whoever clicks becomes the owner and sets a new string.
        Networking.SetOwner(Networking.LocalPlayer, gameObject);
        counter++;
        message = "hello #" + counter + " from "
            + Networking.LocalPlayer.displayName;
        RequestSerialization();      // send it
        Refresh();                   // show it on my own screen too
    }

    public override void OnDeserialization()
    {
        Refresh();                   // a value arrived from the owner
    }

    private void Refresh()
    {
        Show.text = "[" + message.Length + " chars] " + message;
    }
}
```

**Run it (see section 5).** On the Mac you can only press Play (ClientSim); that checks
the scripts run, **not** that syncing works. Real sync needs a second person. Then:
1. Player A clicks the cube. **Pass:** player B's text changes to the same message
   within a second or two.
2. Player B clicks the cube. **Pass:** A's text changes to B's message.
3. **Late joiner:** have a third person (or B, after leaving and rejoining) join
   **after** A has clicked. **Pass:** the new client shows A's last message on its own
   when it arrives, without anyone clicking again.
4. Optional size check: have the chat change the script to send a string of 2,000
   then 10,000 characters; note the largest size that still arrives. This number
   decides how big a save/page can be.

- **Pass:** all three of 1 to 3.
- **Fail:** B never sees the text (usually: sync mode not Manual, or the script is not
  on an object with a collider for `Interact`), or the late joiner stays empty. Send the
  exact symptom and the Console text.
- **Not testable alone:** if you have no friend yet, mark Test 3 "NOT RUN (needs a
  second player)". Do not mark it pass.

---

## 5. Testing from a Mac

**The VRChat game does not run on macOS.** So there is no "Build & Test" with desktop
clients here, and no two clients on one computer. VRChat has said it does not support
the SDK on macOS (2021 bug report), and Mac uploads once failed with a `shell32.dll`
`DllNotFoundException`. One guide (nullpat.ch) says Build & Test is Windows-only but
Build & Publish works on a Mac. **[UNSURE]** all of this may have changed.

You have two ways to test.

### A. ClientSim (press Play in Unity)

1. In Unity, press the **Play** button at the top. ClientSim is part of the Worlds SDK;
   no VRChat client is needed.
2. Use the **Esc** menu in the Game view to spawn extra "remote players".
3. **Limit:** ClientSim simulates only the local player's networking. Deserialization
   is not run for the spawned remote players, and its serializer differs from the real
   one. **Test 3 (sync) cannot be proven in ClientSim.** It only shows that the scripts
   run without errors.

### B. Private upload, then join from the Quest

The Quest needs an **Android** build.

1. **Switch platform.** Menu *File → Build Settings → Android → Switch Platform* (slow
   the first time; needs the Android module from section 2). Or use *Select Platform*
   in the VRChat SDK panel.
2. Menu **VRChat SDK → Show Control Panel**. On the **Authentication** tab, log in.
3. **Builder** tab: fix any issues it lists (a Quest world has limits on size and
   shaders; the proof scene is tiny, so it should be clean).
4. **Build & Publish.** Give the world a name. Before the upload you must choose the
   **AI Usage** option; it is found in the **Content Manager**. **[UNSURE]** exactly
   where the choice appears; tell the chat what you see.
5. Make the world **Private** (visible to you only). **[UNSURE]** this is set on the
   VRChat website (My Worlds) or in-game after the upload, not in the SDK.
6. **Join it from the Quest.** On the VRChat website, open *My Worlds*, pick the world
   and **Create Instance → Invite / Invite+ / Friends**; then join from the VRChat
   app on the Quest. Or find it in the Quest's VRChat under your worlds and create the
   instance there.
7. **A Quest-only world** (Android build only, no Windows build) should be possible.
   **[UNSURE]** whether the SDK demands a PC build first. Report what happens.
8. **Faster loop: Android Build & Test.** This builds straight onto the headset over a
   USB cable using `adb`. It needs the Quest in **developer mode** (set up with Meta
   Quest Developer Hub on the Mac or the Meta phone app), **USB debugging** on, and
   VRChat launched on the headset **once** first. The docs only show Windows examples,
   so **[UNSURE]** on Mac: try it second, after Build & Publish works. If it fails, the
   fallback is steps 4 to 6.
9. **Two people.** A second player needs their own headset and account (a friend).
   Say so plainly: **real two-player sync tests need a friend.** One person alone can
   only run Tests 0, 1, 2 and the single-client half of Test 3.
10. **Clean up.** Every upload goes onto your account. Delete test worlds from the
    VRChat website when finished.

---

## 6. What to send back to the next chat session

Paste this into a new session with the repository open, filled in:

```
Test 0 (opens, compiles, uploads from the Mac): PASS / FAIL
  Unity editor type: Apple Silicon / Intel (Rosetta)   Harmony patch needed: yes/no
  Error text if it failed: ...
Test 1 (compile under UdonSharp): PASS / FAIL
  Console errors (full text, all red lines): ...
Test 2 (Quest speed): PASS / SOFT FAIL / HARD FAIL
  PARLEY timing line on Mac (Play):    ...
  PARLEY timing line on Quest: ...   (or: could not read the Quest log)
Test 3 (synced string): PASS / FAIL / NOT RUN (no second player)
  A -> B arrives: yes/no   B -> A arrives: yes/no   late joiner gets it: yes/no
  Largest string that arrived (if tried): ...
Setup notes: Unity version used: ...  SDK version: ...  ALCOM version: ...
  Quest-only upload worked without a PC build: yes/no
  anything that differed from this document (menu names, steps that did not work): ...
```

Also send: screenshots of any screen that confused you, and which steps in this
document were wrong. The chat will update this file with what really works.

After the tests, the remaining questions in the table at the end of
`docs/vrchat-sync-design.md` (hash speed, owner-leaves behaviour, PlayerData limits) are
checked next, with a small script each, in the order listed there.

---

## 7. If the Mac fails: cloud Windows PC

Use this if Test 0 fails. Hourly options (prices from a guide updated 2026-11-02; **check
the price before you buy**):

| Service | Price |
|---|---|
| AirGPU | from $0.65/hr |
| Paperspace | $0.76/hr (RTX A4000) |
| Vagon | $0.99/hr, billed per minute |
| Shadow PC | $37.99/month flat (only worth it for long work) |

**Budget:** about $15 to $35 to reach a first playtest (estimate from STATUS.md).

What a Windows PC gives you: **Build & Test** with several desktop clients on the one
machine. What it needs: the **VRChat desktop client installed on that PC** (via Steam).
Cloud PCs have no VR headset, so test in desktop mode, and use Quest uploads for the
headset. Do the same steps as above, but use the **VRChat Creator Companion (VCC)**
instead of ALCOM. Delete the cloud PC when you stop, so it stops billing.

---

## Sources

All read 2026-12-18 unless a date is given.

- creators.vrchat.com/worlds/creating-your-first-world (trust rank; upload steps); the
  linked help.vrchat.com article was last updated 2022.
- creators.vrchat.com/sdk/upgrade/current-unity-version (Unity 2022.3.22f1; updated
  2025-10-03)
- creators.vrchat.com/worlds/clientsim (ClientSim limits)
- ask.vrchat.com topic 47156 (Unity security patch, CVE-2025-59489)
- ask.vrchat.com topic 44675 (Apple Silicon crash and Harmony patch; June 2025)
- ask.vrchat.com "building avatars on a Mac long-term" (Sept 2026; Intel-only editor)
- note.com/kikjin (blog note, June 2026; Apple Silicon editor)
- vrc-get.anatawa12.com/alcom (ALCOM v1.1.10)
- nullpat.ch (Mac guide: Build & Test Windows-only, Build & Publish works)
- vagon.io/guides/best-cloud-pc-services (cloud prices; updated 2026-11-02)
- VRChat SDK release 3.10.6 notes (2026-10-30)
