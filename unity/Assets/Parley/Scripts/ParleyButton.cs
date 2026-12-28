// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// UNTESTED: written without Unity. See docs/unity-scripts.md.
using UdonSharp;
using UnityEngine;

namespace Parley.World
{
    /// <summary>A panel button. The UI Button's OnClick calls SendCustomEvent("Click") on this object.</summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.None)]
    public class ParleyButton : UdonSharpBehaviour
    {
        public const int CHOICE = 0;   // one of the list buttons (index = position on the page)
        public const int BACK = 1;
        public const int PREV = 2;
        public const int NEXT = 3;
        public const int SUBMIT = 4;   // the submit toggle
        public const int READY = 5;
        public const int PAUSE = 6;    // host: pause or resume
        public const int FORCE = 7;    // host: end the phase now
        public const int HERE = 8;     // become the host
        public const int CLEAR = 9;    // clear my sheet
        public const int LOAD = 10;    // host: load the game code typed into the input field
        public const int DRAW = 11;    // vote to end the game as a draw, or take the vote back

        public ParleyWorld world;
        public int kind;
        public int index;

        public void Click() { world.OnButton(kind, index); }
        // used by VRChat's own interaction if the button is a plain collider instead of UI
        public override void Interact() { world.OnButton(kind, index); }
    }
}
