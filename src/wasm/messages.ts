export type Work =
  | { kind: "init"; generation: number; pageSize: number; budget: number }
  | { kind: "bounds"; boxes: Float32Array }
  | { kind: "chunk"; index: number; key: string }
  | { kind: "geometry"; page: number; lod: number; indices: Uint32Array };

export interface RequestMessage {
  id: number;
  job: Work;
}

export interface Reply {
  id: number;
  bytes?: Uint8Array;
  hasReach?: boolean;
  error?: string;
  wasmMs: number;
  workerMs: number;
  pageBytes: number;
}
