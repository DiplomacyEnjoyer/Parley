// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// UNTESTED: written without Unity. Menu: Parley > Build world objects.
// Creates the objects the scripts need (engine components, synced objects, the order
// panel, the wall panel, a board with markers) and wires them together, so nothing has
// to be dragged by hand. Run it once in an empty scene; run it again only after deleting
// the "Parley" object it made.
#if UNITY_EDITOR
using System;
using UnityEditor;
using UnityEditor.Events;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;
using UdonSharp;
using UdonSharpEditor;
using VRC.Udon;
using Parley.Engine;
using Parley.World;

namespace Parley.WorldEditor
{
    public static class ParleyWorldBuilder
    {
        const int PROV_POOL = 128;
        const int UNIT_POOL = 96;
        const int SLOT_POOL = 24;
        const int PAGE = 12;

        static ParleyWorld world;

        [MenuItem("Parley/Build world objects")]
        public static void Build()
        {
            if (GameObject.Find("Parley") != null) { EditorUtility.DisplayDialog("Parley", "There is already a Parley object in this scene. Delete it first.", "OK"); return; }
            GameObject root = new GameObject("Parley");

            // ---- the engine: one object per class ----
            GameObject eng = Child(root, "Engine");
            world = Add<ParleyWorld>(root);
            world.map = Add<MapData>(Child(eng, "Map"));
            world.state = Add<BoardState>(Child(eng, "State"));
            world.scratch = Add<BoardState>(Child(eng, "Scratch"));
            world.heldState = Add<BoardState>(Child(eng, "HeldState"));
            world.adj = Add<Adjudicator>(Child(eng, "Adjudicator"));
            world.pad = Add<Adjudicator>(Child(eng, "MyOrdersAdjudicator"));
            world.options = Add<OptionGenerator>(Child(eng, "Options"));
            world.codec = Add<GameCodec>(Child(eng, "Codec"));
            world.history = Add<GameHistory>(Child(eng, "History"));
            world.seal = Add<OrderSeal>(Child(eng, "Seal"));
            world.announce = Add<Announcement>(Child(eng, "Announcement"));
            world.dice = Add<Dice>(Child(eng, "Dice"));
            world.standard = Add<StandardRules>(Child(eng, "StandardRules"));
            world.purse = Add<PurseRules>(Child(eng, "PurseRules"));
            world.rules = Add<Ruleset>(Child(eng, "Ruleset"));
            world.flow = Add<GameFlow>(Child(eng, "Flow"));
            world.diff = Add<PositionDiff>(Child(eng, "PositionDiff"));
            world.node = Add<NetNode>(Child(eng, "Net"));

            // ---- synced objects ----
            GameObject syncRoot = Child(root, "Sync");
            int total = 2 + NetNode.MAX_PAGES + SLOT_POOL;
            world.syncs = new ParleySync[total];
            for (int i = 0; i < total; i++)
            {
                string name = i == 0 ? "hub" : (i == 1 ? "hubrec" : (i < 2 + NetNode.MAX_PAGES ? "page" + (i - 2) : "slot" + (i - 2 - NetNode.MAX_PAGES)));
                ParleySync s = Add<ParleySync>(Child(syncRoot, name));
                s.world = world;
                s.isSlot = i >= 2 + NetNode.MAX_PAGES;
                s.fixedId = s.isSlot ? "" : name;
                world.syncs[i] = s;
                Apply(s);
            }

            BuildPanel(root);
            BuildWall(root);
            BuildBoardObjects(root);

            // the map file: pick any .pmap that was imported as a text asset (rename .pmap to .pmap.txt)
            string[] guids = AssetDatabase.FindAssets("t:TextAsset ring7");
            if (guids.Length > 0) world.mapFile = AssetDatabase.LoadAssetAtPath<TextAsset>(AssetDatabase.GUIDToAssetPath(guids[0]));
            Apply(world);
            // every engine object must also hold its own links; Start() of ParleyWorld fills the rest
            EditorUtility.DisplayDialog("Parley", "Built. Set 'Map File' on the Parley object to the board you want (a .pmap renamed to .pmap.txt). Then press Play.", "OK");
        }

        // ---------------------------------------------------------------

        static void BuildPanel(GameObject root)
        {
            GameObject panel = Child(root, "PrivatePanel");
            panel.transform.position = new Vector3(0f, 1.5f, 1.5f);
            Canvas c = panel.AddComponent<Canvas>(); c.renderMode = RenderMode.WorldSpace;
            panel.AddComponent<GraphicRaycaster>();
            // VRChat needs this to make a world-space canvas clickable. Layer must stay Default (not UI).
            panel.AddComponent<VRC.SDK3.Components.VRCUiShape>();
            RectTransform rt = panel.GetComponent<RectTransform>();
            rt.sizeDelta = new Vector2(900, 2040); // tall enough for the lowest buttons: clicks outside the canvas are lost
            rt.localScale = Vector3.one * 0.001f;

            world.statusText = Label(panel, "Status", new Vector2(0, 520), new Vector2(880, 110), 34);
            world.hintText = Label(panel, "Hint", new Vector2(0, 440), new Vector2(880, 70), 28);
            world.sheetSummaryText = Label(panel, "Sheet", new Vector2(-300, -120), new Vector2(280, 700), 24);
            world.choiceLabels = new Text[PAGE];
            world.choiceObjects = new GameObject[PAGE];
            for (int i = 0; i < PAGE; i++)
            {
                Button b = MakeButton(panel, "Choice" + i, new Vector2(100, 360 - i * 78), new Vector2(620, 70), ParleyButton.CHOICE, i, out world.choiceLabels[i]);
                world.choiceObjects[i] = b.gameObject;
            }
            Text t;
            MakeButton(panel, "Back", new Vector2(-300, -620), new Vector2(150, 70), ParleyButton.BACK, 0, out t).GetComponentInChildren<Text>().text = "Back";
            MakeButton(panel, "Prev", new Vector2(-130, -620), new Vector2(150, 70), ParleyButton.PREV, 0, out t).GetComponentInChildren<Text>().text = "Prev";
            MakeButton(panel, "Next", new Vector2(40, -620), new Vector2(150, 70), ParleyButton.NEXT, 0, out t).GetComponentInChildren<Text>().text = "Next";
            MakeButton(panel, "Clear", new Vector2(210, -620), new Vector2(150, 70), ParleyButton.CLEAR, 0, out t).GetComponentInChildren<Text>().text = "Clear";
            world.drawButton = MakeButton(panel, "Draw", new Vector2(375, -620), new Vector2(150, 70), ParleyButton.DRAW, 0, out world.drawLabel).gameObject;
            // the submit toggle is large and far from the order buttons (design note 4)
            MakeButton(panel, "Submit", new Vector2(-150, -730), new Vector2(450, 110), ParleyButton.SUBMIT, 0, out world.submitLabel);
            MakeButton(panel, "Ready", new Vector2(250, -730), new Vector2(300, 110), ParleyButton.READY, 0, out world.readyLabel);
            GameObject host = Child(panel, "HostButtons");
            host.AddComponent<RectTransform>();
            world.hostButtons = host;
            MakeButton(host, "Pause", new Vector2(-330, -850), new Vector2(200, 80), ParleyButton.PAUSE, 0, out world.pauseLabel);
            MakeButton(host, "Force", new Vector2(-100, -850), new Vector2(200, 80), ParleyButton.FORCE, 0, out t).GetComponentInChildren<Text>().text = "End phase";
            MakeButton(host, "Here", new Vector2(130, -850), new Vector2(200, 80), ParleyButton.HERE, 0, out t).GetComponentInChildren<Text>().text = "Host here";
            // paste a game code: VRChat's keyboard types into a UI InputField
            GameObject inp = Child(host, "CodeInput");
            Image ibg = inp.AddComponent<Image>(); ibg.color = new Color(0.1f, 0.1f, 0.15f);
            InputField field = inp.AddComponent<InputField>();
            RectTransform ir = inp.GetComponent<RectTransform>(); ir.anchoredPosition = new Vector2(-150, -950); ir.sizeDelta = new Vector2(560, 70);
            Text itext = Label(inp, "Text", Vector2.zero, new Vector2(540, 70), 24);
            Text iplace = Label(inp, "Placeholder", Vector2.zero, new Vector2(540, 70), 24);
            iplace.text = "paste a game code, then Load code"; iplace.color = Color.gray;
            field.textComponent = itext; field.placeholder = iplace; field.lineType = InputField.LineType.SingleLine;
            world.codeInput = field;
            MakeButton(host, "LoadCode", new Vector2(250, -950), new Vector2(250, 70), ParleyButton.LOAD, 0, out t).GetComponentInChildren<Text>().text = "Load code";
            // the panel needs a collider to be clickable; the SDK adds one on upload if missing, but add it so ClientSim works
            BoxCollider bc = panel.AddComponent<BoxCollider>(); bc.size = new Vector3(900, 2040, 10); bc.isTrigger = true;
        }

        static void BuildWall(GameObject root)
        {
            GameObject wall = Child(root, "WallPanel");
            wall.transform.position = new Vector3(0f, 2.5f, 4f);
            Canvas c = wall.AddComponent<Canvas>(); c.renderMode = RenderMode.WorldSpace;
            RectTransform rt = wall.GetComponent<RectTransform>();
            rt.sizeDelta = new Vector2(1600, 700); rt.localScale = Vector3.one * 0.003f;
            world.wallStatusText = Label(wall, "WallStatus", new Vector2(0, 280), new Vector2(1500, 120), 72);
            world.wallCodeText = Label(wall, "WallCode", new Vector2(0, -60), new Vector2(1500, 500), 22);
        }

        static void BuildBoardObjects(GameObject root)
        {
            GameObject board = Child(root, "Board");
            board.transform.position = new Vector3(0f, 0.9f, 0f);
            world.boardRoot = board.transform;
            GameObject table = GameObject.CreatePrimitive(PrimitiveType.Cube);
            table.name = "Surface"; table.transform.SetParent(board.transform, false);
            table.transform.localScale = new Vector3(world.boardWidth + 0.1f, 0.02f, world.boardDepth + 0.1f);
            table.transform.localPosition = new Vector3(0, -0.011f, 0);

            world.provMarkers = new Transform[PROV_POOL];
            world.provDiscs = new Renderer[PROV_POOL];
            world.provLabels = new Text[PROV_POOL];
            for (int i = 0; i < PROV_POOL; i++)
            {
                GameObject g = Child(board, "Prov" + i);
                GameObject disc = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                disc.transform.SetParent(g.transform, false);
                disc.transform.localScale = new Vector3(0.09f, 0.002f, 0.09f);
                UnityEngine.Object.DestroyImmediate(disc.GetComponent<Collider>());
                GameObject lab = Child(g, "Label");
                Canvas lc = lab.AddComponent<Canvas>(); lc.renderMode = RenderMode.WorldSpace;
                lab.transform.localPosition = new Vector3(0, 0.01f, 0);
                lab.transform.localRotation = Quaternion.Euler(90, 0, 0);
                RectTransform lr = lab.GetComponent<RectTransform>(); lr.sizeDelta = new Vector2(200, 80); lr.localScale = Vector3.one * 0.0007f;
                Text t = Label(lab, "T", Vector2.zero, new Vector2(200, 80), 40);
                world.provMarkers[i] = g.transform; world.provDiscs[i] = disc.GetComponent<Renderer>(); world.provLabels[i] = t;
            }
            world.unitMarkers = new Transform[UNIT_POOL];
            world.unitRenderers = new Renderer[UNIT_POOL];
            for (int i = 0; i < UNIT_POOL; i++)
            {
                GameObject u = GameObject.CreatePrimitive(PrimitiveType.Cube);
                u.name = "Unit" + i; u.transform.SetParent(board.transform, false);
                UnityEngine.Object.DestroyImmediate(u.GetComponent<Collider>());
                world.unitMarkers[i] = u.transform; world.unitRenderers[i] = u.GetComponent<Renderer>();
            }
        }

        // ---------------------------------------------------------------
        // helpers

        static GameObject Child(GameObject parent, string name)
        {
            GameObject g = new GameObject(name);
            g.transform.SetParent(parent.transform, false);
            return g;
        }

        static T Add<T>(GameObject g) where T : UdonSharpBehaviour
        {
            return UdonSharpUndo.AddComponent<T>(g);
        }

        static void Apply(UdonSharpBehaviour b) { b.ApplyProxyModifications(); }

        static Text Label(GameObject parent, string name, Vector2 pos, Vector2 size, int fontSize)
        {
            GameObject g = Child(parent, name);
            Text t = g.AddComponent<Text>();
            t.font = Resources.GetBuiltinResource<Font>("Arial.ttf");
            t.fontSize = fontSize; t.alignment = TextAnchor.UpperLeft; t.color = Color.white;
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow;
            RectTransform r = t.rectTransform; r.anchoredPosition = pos; r.sizeDelta = size;
            return t;
        }

        static Button MakeButton(GameObject parent, string name, Vector2 pos, Vector2 size, int kind, int index, out Text label)
        {
            GameObject g = Child(parent, name);
            Image img = g.AddComponent<Image>(); img.color = new Color(0.2f, 0.25f, 0.35f);
            Button b = g.AddComponent<Button>();
            RectTransform r = g.GetComponent<RectTransform>(); r.anchoredPosition = pos; r.sizeDelta = size;
            label = Label(g, "Text", Vector2.zero, size, 28);
            label.alignment = TextAnchor.MiddleCenter;
            ParleyButton pb = Add<ParleyButton>(g);
            pb.world = world; pb.kind = kind; pb.index = index;
            Apply(pb);
            // OnClick -> UdonBehaviour.SendCustomEvent("Click")
            UdonBehaviour ub = UdonSharpEditorUtility.GetBackingUdonBehaviour(pb);
            UnityEventTools.AddStringPersistentListener(b.onClick, new UnityAction<string>(ub.SendCustomEvent), "Click");
            return b;
        }
    }
}
#endif
