/* Two short original loops, written as notes and rendered to audio in the browser. No files, no licences. */
window.LOOPS = [
  { title: "night shift (loop)", bpm: 84, lead: "triangle", chords: [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]], tune: [76, 0, 72, 0, 74, 72, 0, 67, 69, 0, 72, 0, 76, 0, 74, 0, 71, 0, 67, 0, 72, 71, 0, 64, 67, 0, 71, 0, 74, 0, 72, 0] },
  { title: "petals (loop)", bpm: 104, lead: "square", chords: [[50, 57, 60, 65], [55, 59, 62, 65], [48, 55, 59, 64], [57, 60, 64, 67]], tune: [77, 0, 74, 72, 0, 69, 0, 72, 74, 0, 71, 0, 67, 0, 71, 74, 76, 0, 72, 0, 71, 0, 67, 0, 72, 0, 76, 74, 0, 72, 69, 0] },
];
window.renderLoop = async (t) => {
  const rate = 22050, beat = 60 / t.bpm, bars = 16, secs = bars * 4 * beat, c = new OfflineAudioContext(1, Math.ceil(secs * rate), rate);
  const out = c.createBiquadFilter(); out.type = "lowpass"; out.frequency.value = 3200; out.connect(c.destination);
  const note = (midi, at, len, type, vol) => { const o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.value = 440 * 2 ** ((midi - 69) / 12);
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + .015); g.gain.exponentialRampToValueAtTime(.0008, at + len); o.connect(g).connect(out); o.start(at); o.stop(Math.min(at + len, secs)); };
  const hiss = c.createBuffer(1, 1200, rate), d = hiss.getChannelData(0); for (let i = 0; i < 1200; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / 220);
  for (let b = 0; b < bars; b++) {
    const at = b * 4 * beat, ch = t.chords[b % 4];
    ch.forEach((n) => note(n, at, 4 * beat, "triangle", .07)); note(ch[0] - 12, at, 1.8 * beat, "sine", .26); note(ch[0] - 12, at + 2.5 * beat, 1.3 * beat, "sine", .2);
    if (b > 3) for (let i = 0; i < 8; i++) { const n = t.tune[(b % 4) * 8 + i]; if (n) note(n, at + i * beat / 2, beat * .9, t.lead, t.lead === "square" ? .04 : .11); }
    if (b > 1) for (let i = 0; i < 4; i++) { const s = c.createBufferSource(), g = c.createGain(); s.buffer = hiss; g.gain.value = i % 2 ? .13 : .05; s.connect(g).connect(out); s.start(at + i * beat); }
  }
  const pcm = (await c.startRendering()).getChannelData(0), v = new DataView(new ArrayBuffer(44 + pcm.length * 2)), str = (o, s) => [...s].forEach((x, i) => v.setUint8(o + i, x.charCodeAt(0)));
  str(0, "RIFF"); v.setUint32(4, 36 + pcm.length * 2, true); str(8, "WAVEfmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, rate, true); v.setUint32(28, rate * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); str(36, "data"); v.setUint32(40, pcm.length * 2, true);
  pcm.forEach((x, i) => v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, x)) * 32767, true));
  return URL.createObjectURL(new Blob([v], { type: "audio/wav" }));
};
