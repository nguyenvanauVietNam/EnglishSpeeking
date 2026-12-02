class WaveRecorder extends AudioWorkletProcessor {
  constructor() {
    super();
    this.samples = new Int16Array(2048);
    this.used = 0;
    this.total = 0;
    this.stopped = false;
    this.port.onmessage = () => this.finish();
  }

  flush() {
    if (!this.used) return;
    const chunk = this.samples.slice(0, this.used);
    this.port.postMessage(chunk, [chunk.buffer]);
    this.used = 0;
  }

  finish() {
    if (this.stopped) return;
    this.stopped = true;
    this.flush();
    this.port.postMessage("done");
  }

  process(inputs) {
    if (this.stopped) return false;
    const channel = inputs[0][0];
    if (!channel) return true;
    for (const sample of channel) {
      this.samples[this.used++] = Math.round(Math.max(-1, Math.min(1, sample)) * 32767);
      if (this.used === this.samples.length) this.flush();
      if (++this.total >= 45 * sampleRate) {
        this.finish();
        return false;
      }
    }
    return true;
  }
}

registerProcessor("wave-recorder", WaveRecorder);
