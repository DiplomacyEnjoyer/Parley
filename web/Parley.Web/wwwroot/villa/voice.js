// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Voices. Each pair of browsers has its own direct connection (WebRTC), so there is no voice
// service to pay for. A voice is only sent to people who could hear it: same room, near
// enough, not muted. Someone outside a locked room gets no sound at all, not a quiet one.

/** How loud a voice is at a distance in metres. Whispering carries about two steps. */
export function loudness(metres, whisper) {
  const near = whisper ? .7 : 1.5, gone = whisper ? 2.2 : 12;
  if (metres >= gone) return 0;
  const fade = Math.min(1, (gone - metres) / (gone * .45));
  return Math.min(1, near / metres) * fade * fade * (3 - 2 * fade);
}
export const carries = (a, b, whisper, slack = 0) => a.zone === b.zone && Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z) < (whisper ? 2.2 : 12) + slack;

export class Voices {
  constructor(ac, ice, send) { this.ac = ac; this.ice = ice; this.send = send; this.links = new Map(); this.track = null; this.out = ac.createGain(); this.out.connect(ac.destination); }

  setMic(stream) { this.track = stream ? stream.getAudioTracks()[0] : null; for (const l of this.links.values()) this.gate(l, l.open, true); }

  /** `calling`: exactly one of the two browsers starts the conversation. */
  add(id, calling) {
    this.drop(id);
    const pc = new RTCPeerConnection({ iceServers: this.ice }), l = { id, pc, calling, open: false, sender: null, queue: Promise.resolve(), heard: 0 };
    this.links.set(id, l);
    pc.onicecandidate = e => { if (e.candidate) this.send(id, { ice: e.candidate.toJSON() }); };
    pc.ontrack = e => this.listen(l, e.track);
    pc.onconnectionstatechange = () => { if (pc.connectionState === 'failed') { l.lost = true; clearTimeout(l.again); l.again = setTimeout(() => calling ? this.offer(l, true) : this.send(id, { again: 1 }), 1500 + Math.random() * 1500); } if (pc.connectionState === 'connected') l.lost = false; };
    if (calling) { l.sender = pc.addTransceiver('audio', { direction: 'sendrecv' }).sender; this.gate(l, l.open, true); this.offer(l); }
    return l;
  }
  offer(l, restart) { this.later(l, async () => { if (l.pc.signalingState !== 'stable') return; await l.pc.setLocalDescription(await l.pc.createOffer({ iceRestart: !!restart })); this.send(l.id, { sdp: l.pc.localDescription.toJSON() }); }); }
  later(l, job) { l.queue = l.queue.then(() => { if (l.pc.signalingState !== 'closed') return job(); }).catch(e => console.warn('voice link', l.id, e)); }

  signal(id, d) {
    const l = this.links.get(id) || (d.sdp && d.sdp.type === 'offer' ? this.add(id, false) : null); if (!l) return;
    if (d.again) { if (l.calling) this.offer(l, true); return; }
    this.later(l, async () => {
      if (d.ice) return l.pc.addIceCandidate(d.ice);
      if (!d.sdp) return;
      await l.pc.setRemoteDescription(d.sdp); if (d.sdp.type !== 'offer') return;
      const t = l.pc.getTransceivers()[0]; if (!t) return;
      t.direction = 'sendrecv'; l.sender = t.sender; await this.gate(l, l.open, true);
      await l.pc.setLocalDescription(await l.pc.createAnswer()); this.send(id, { sdp: l.pc.localDescription.toJSON() });
    });
  }

  /** Give this person my microphone, or take it away from them. */
  gate(l, open, force) { if (l.open === open && !force) return; l.open = open; return l.sender && l.sender.replaceTrack(open ? this.track : null).catch(e => console.warn('voice gate', l.id, e)); }

  listen(l, track) {
    const { ac } = this, stream = new MediaStream([track]);
    l.el = new Audio(); l.el.muted = true; l.el.srcObject = stream; l.el.play().catch(() => { }); // Chrome only lets a remote voice into the audio graph once an element plays it
    l.src = ac.createMediaStreamSource(stream); l.gain = ac.createGain(); l.gain.gain.value = 0;
    l.pan = new PannerNode(ac, { panningModel: 'HRTF', distanceModel: 'linear', rolloffFactor: 0, positionZ: -1 });
    l.src.connect(l.gain).connect(l.pan).connect(this.out);
  }

  /** me and others: {x, y, z, zone}; my yaw and my voice settings; others also carry `whisper`. */
  update(me, others) {
    const t = this.ac.currentTime;
    for (const l of this.links.values()) {
      const o = others.get(l.id); if (!o) continue;
      this.gate(l, !me.muted && !!this.track && carries(me, o, me.whisper, l.open ? .6 : 0));
      if (!l.gain) continue;
      const dx = o.x - me.x, dy = o.y - me.y, dz = o.z - me.z, d = Math.hypot(dx, dy, dz);
      l.heard = me.zone === o.zone ? loudness(d, o.whisper) : 0; l.gain.gain.setTargetAtTime(l.heard, t, .06);
      // turned into my own head's directions: x to my right, minus z ahead
      const s = Math.sin(me.yaw), c = Math.cos(me.yaw), k = d < .01 ? 0 : 1 / d, right = (-dx * c + dz * s) * k, ahead = (dx * s + dz * c) * k;
      l.pan.positionX.setTargetAtTime(right, t, .04); l.pan.positionY.setTargetAtTime(dy * k, t, .04); l.pan.positionZ.setTargetAtTime(d < .01 ? -1 : -ahead, t, .04);
    }
  }
  lost() { return [...this.links.values()].filter(l => l.lost).map(l => l.id); }
  drop(id) { const l = this.links.get(id); if (!l) return; this.links.delete(id); clearTimeout(l.again); l.src && l.src.disconnect(); l.gain && l.gain.disconnect(); l.pan && l.pan.disconnect(); if (l.el) l.el.srcObject = null; l.pc.close(); }
  clear() { for (const id of [...this.links.keys()]) this.drop(id); }
}
