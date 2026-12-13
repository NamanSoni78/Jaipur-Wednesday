export type Work =
  | { kind: "init"; generation: number; pageSize: number; budget: number }
  | { kind: "chunk"; index: number; key: string }
  | { kind: "geometry"; page: number; lod: number; indices: Uint32Array };

export interface RequestMessage {
  id: number;
  job: Work;
}

export interface Reply {
  id: number;
  bytes?: Uint8Array;
  error?: string;
  wasmMs: number;
  workerMs: number;
  pageBytes: number;
}
