// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// UNTESTED: written without Unity. See docs/unity-scripts.md.
using UdonSharp;
using UnityEngine;
using VRC.SDKBase;
using VRC.Udon.Common.Interfaces;

namespace Parley.World
{
    /// <summary>
    /// One synced string. The scene holds a fixed set of these: "hub", "hubrec", "page0".."page63"
    /// (fixed ids) and a pool of player slots (the id "slot:NAME" is written by whoever claims
    /// the object). The game logic is in NetNode; this object only carries text and reports
    /// what it received and who owns it.
    /// </summary>
    [UdonBehaviourSyncMode(BehaviourSyncMode.Manual)]
    public class ParleySync : UdonSharpBehaviour
    {
        public ParleyWorld world;
        /// <summary>Fixed id for hub/hubrec/pages; empty for a slot-pool object.</summary>
        public string fixedId = "";
        public bool isSlot;

        [UdonSynced] public string syncId = "";
        [UdonSynced] public string syncText = "";

        public string Id() { return isSlot ? syncId : fixedId; }

        /// <summary>Writes text (the caller must own this object) and sends it.</summary>
        public void Write(string id, string text)
        {
            if (isSlot) syncId = id;
            syncText = text;
            RequestSerialization();
            // the owner does not get OnDeserialization for its own write
            world.OnSyncReceived(this);
        }

        public override void OnDeserialization()
        {
            world.OnSyncReceived(this);
        }

        public override void OnOwnershipTransferred(VRCPlayerApi player)
        {
            world.OnSyncOwner(this);
        }
    }
}
