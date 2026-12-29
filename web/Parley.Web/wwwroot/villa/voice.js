// This Source Code Form is subject to the terms of the Mozilla Public
// License, v. 2.0. If a copy of the MPL was not distributed with this
// file, You can obtain one at https://mozilla.org/MPL/2.0/.
//
// Voices. Each pair of browsers has its own direct connection (WebRTC), so there is no voice
// service to pay for. A voice is only sent to people who could hear it: same room, near
// enough, not muted. Someone outside a locked room gets no sound at all, not a quiet one.

/** Before the game everybody hears everybody, wherever they stand; only the shut rooms stay private. */
export const EVERYWHERE = 1000;
/** How loud a voice is at a distance in metres, if it carries `reach` metres: a whisper about two steps, a call right across the villa (whisper.js). */
export function loudness(metres, reach = 12) {
  if (reach === EVERYWHERE) return Math.min(1, Math.max(.55, 2.5 / metres));
  const near = Math.min(2, .5 + reach / 12), gone = reach;
  if (metres >= gone) return 0;
  const fade = Math.min(1, (gone - metres) / (gone * .45));
  return Math.min(1, near / metres) * fade * fade * (3 - 2 * fade);
}
/** In a crowd each person is sent the voices of the nearest few only: every line costs the sender's device work of its own, and more voices than this are only noise. */
export const CROWD = 8;
/** Is my voice one of those that reach `o`? Whoever has spoken lately goes before the silent ones. `all`: everybody but me. */
export function among(me, o, all, slack = 0) {
  const d = apart(me, o); let before = 0; for (const p of all) if (p !== o && p.zone === o.zone && (p.lately || !me.lately) && (p.lately && !me.lately || apart(p, o) < d)) before++;
  return before < CROWD + slack; }
const CLOSE = 2.2, apart = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const carries = (a, b, reach, slack = 0) => a.zone === b.zone && apart(a, b) < reach + slack;

/** Asks the other browser to send almost nothing while its owner is silent. With many people most lines are silent most of the time. */
const sparing = d => ({ type: d.type, sdp: d.sdp.replace(/^(a=fmtp:\d+ minptime=.*)$/gm, (l) => /usedtx/.test(l) ? l : l + ';usedtx=1') });

export class Voices {
  constructor(ac, ice, send) { this.ac = ac; this.ice = ice; this.send = send; this.links = new Map(); this.ear = null; this.out = ac.createGain(); this.out.connect(ac.destination); }

  /** ear: { near, far }, the two copies of my voice (whisper.js), or null without a microphone. */
  setMic(ear) { this.ear = ear; for (const l of this.links.values()) this.gate(l, l.open, true); }

  /** `calling`: exactly one of the two browsers starts the conversation. */
  add(id, calling) {
    this.drop(id); if (typeof RTCPeerConnection === 'undefined') return null; // a browser without voices can still play
    const pc = new RTCPeerConnection({ iceServers: this.ice }), l = { id, pc, calling, open: '', sender: null, queue: Promise.resolve(), heard: 0 };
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
      await l.pc.setRemoteDescription(sparing(d.sdp)); if (d.sdp.type !== 'offer') return;
      const t = l.pc.getTransceivers()[0]; if (!t) return;
      t.direction = 'sendrecv'; l.sender = t.sender; await this.gate(l, l.open, true);
      await l.pc.setLocalDescription(await l.pc.createAnswer()); this.send(id, { sdp: l.pc.localDescription.toJSON() });
    });
  }

  /** Which copy of my voice this person gets: 'near', 'far' or none ('') at all. */
  gate(l, open, force) { if (l.open === open && !force) return; l.open = open; return l.sender && l.sender.replaceTrack(open && this.ear ? this.ear[open] : null).catch(e => console.warn('voice gate', l.id, e)); }

  listen(l, track) {
    const { ac } = this, stream = new MediaStream([track]);
    l.el = new Audio(); l.el.muted = true; l.el.srcObject = stream; l.el.play().catch(() => { }); // Chrome only lets a remote voice into the audio graph once an element plays it
    l.src = ac.createMediaStreamSource(stream); l.gain = ac.createGain(); l.gain.gain.value = 0;
    l.pan = new PannerNode(ac, { panningModel: 'HRTF', distanceModel: 'linear', rolloffFactor: 0, positionZ: -1 });
    l.src.connect(l.gain).connect(l.pan).connect(this.out);
  }

  /** me and others: {x, y, z, zone}; my yaw and my voice settings; others also carry `reach`, how far they can be heard; `lately`: has spoken in the last few seconds. */
  update(me, others) {
    const t = this.ac.currentTime, all = others.size > CROWD ? [...others.values()] : [];
    for (const l of this.links.values()) {
      const o = others.get(l.id); if (!o) continue;
      // whispering decides itself which copy is silent (whisper.js), so only being far away or out of the room cuts the line
      const d0 = apart(me, o); this.gate(l, me.muted || !this.ear || !among(me, o, all, l.open ? 1 : 0) || !carries(me, o, Math.max(12, me.reach), l.open ? .6 : 0) || me.reach < 12 && me.reach > CLOSE && d0 > me.reach + .6 ? '' : d0 < CLOSE + (l.open === 'near' ? .3 : 0) ? 'near' : 'far');
      if (!l.gain) continue;
      const dx = o.x - me.x, dy = o.y - me.y, dz = o.z - me.z, d = Math.hypot(dx, dy, dz);
      l.heard = me.zone === o.zone ? loudness(d, o.reach) : 0; l.gain.gain.setTargetAtTime(l.heard, t, .06);
      // turned into my own head's directions: x to my right, minus z ahead
      const s = Math.sin(me.yaw), c = Math.cos(me.yaw), k = d < .01 ? 0 : 1 / d, right = (-dx * c + dz * s) * k, ahead = (dx * s + dz * c) * k;
      l.pan.positionX.setTargetAtTime(right, t, .04); l.pan.positionY.setTargetAtTime(dy * k, t, .04); l.pan.positionZ.setTargetAtTime(d < .01 ? -1 : -ahead, t, .04);
    }
  }
  lost() { return [...this.links.values()].filter(l => l.lost).map(l => l.id); }
  drop(id) { const l = this.links.get(id); if (!l) return; this.links.delete(id); clearTimeout(l.again); l.src && l.src.disconnect(); l.gain && l.gain.disconnect(); l.pan && l.pan.disconnect(); if (l.el) l.el.srcObject = null; l.pc.close(); }
  clear() { for (const id of [...this.links.keys()]) this.drop(id); }
}
